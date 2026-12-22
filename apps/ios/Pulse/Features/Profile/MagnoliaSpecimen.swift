import SwiftUI
import WebKit

/// A portable, public art asset. This view accepts no account ID, growth frame,
/// API client, consent or session. It never replaces the person's signed tree.
struct MagnoliaSpecimenOption: View {
    @Environment(\.scenePhase) private var scenePhase
    @State private var show = false

    private var specimen: URL? {
        guard let index = Bundle.main.url(forResource: "magnolia-sapling", withExtension: "html",
                                         subdirectory: "magnolia"),
              let files = try? FileManager.default.contentsOfDirectory(atPath: index.deletingLastPathComponent().path)
        else { return nil }
        let fileset = Set(files)
        let required = ["magnolia-specimen.css", "magnolia-specimen.js", "magnolia-sapling-manifest.js"]
        guard required.allSatisfy(fileset.contains), (0..<109).allSatisfy({
            fileset.contains(String(format: "magnolia-sapling-p%03d.js", $0))
        }) else { return nil }
        return index
    }

    var body: some View {
        if let specimen {
            VStack(alignment: .leading, spacing: 5) {
                Button(show ? "Close Magnolia specimen" : "View Magnolia sapling specimen") { show.toggle() }
                    .frame(minHeight: 44)
                if show {
                    Text("One authored sapling pose, separate from your Living Tree.")
                        .font(.caption).foregroundStyle(.secondary)
                    MagnoliaSpecimenWebView(index: specimen)
                        .frame(height: 272)
                        .clipShape(RoundedRectangle(cornerRadius: 14))
                }
            }
            .onChange(of: scenePhase) { _, phase in if phase != .active { show = false } }
        }
    }
}

private struct MagnoliaSpecimenWebView: UIViewRepresentable {
    let index: URL
    func makeCoordinator() -> Fence { Fence(index: index) }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .nonPersistent()
        config.preferences.javaScriptCanOpenWindowsAutomatically = false
        config.defaultWebpagePreferences.allowsContentJavaScript = true
        let view = WKWebView(frame: .zero, configuration: config)
        view.navigationDelegate = context.coordinator
        view.isOpaque = false
        view.backgroundColor = .clear
        view.scrollView.backgroundColor = .clear
        view.scrollView.isScrollEnabled = false
        view.loadFileURL(index, allowingReadAccessTo: index.deletingLastPathComponent())
        return view
    }

    func updateUIView(_ view: WKWebView, context: Context) {}

    static func dismantleUIView(_ view: WKWebView, coordinator: Fence) {
        view.stopLoading()
        view.navigationDelegate = nil
    }

    final class Fence: NSObject, WKNavigationDelegate {
        let index: URL
        init(index: URL) { self.index = index.standardizedFileURL }

        func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                     decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            guard navigationAction.targetFrame?.isMainFrame == true,
                  let url = navigationAction.request.url, url.isFileURL,
                  url.standardizedFileURL == index else {
                decisionHandler(.cancel); return
            }
            decisionHandler(.allow)
        }
    }
}
