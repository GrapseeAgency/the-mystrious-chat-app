import SwiftUI
import UIKit

/// R44 section-5 "Media URL authorization/revocation" - the authenticated
/// image fetch for every /api/uploads/ surface. SwiftUI's AsyncImage cannot
/// attach request headers, so previously-reachable media URLs were fetched
/// anonymously and could never be revoked per membership/lifetime. This
/// component mirrors AsyncImage's ergonomics (url + placeholder/content
/// closures) but rides a URLSession whose requests carry
/// `Authorization: Bearer <session token>` when one exists. Header-less
/// requests keep the documented migration window (web + pre-token natives).
///
/// R45 re-audit: the bearer token attaches ONLY when the URL targets the
/// configured gateway origin. `PulseEndpoints.mediaURL`/
/// `PulseTheme.photoURL` pass absolute external http(s) URLs straight
/// through (link-preview images, legacy absolute avatar paths), and a
/// host-blind token would leak the session credential to third-party
/// servers. External URLs always ride headerless.
public struct PulseMediaImage<Placeholder: View, Content: View>: View {
    private let url: URL?
    private let requireFreshAuthorization: Bool
    private let requireUnmetered:Bool
    private let onFailure: (() -> Void)?
    private let loadAuthorized: ((URL) async -> UIImage?)?
    private let content: (UIImage) -> Content
    private let placeholder: () -> Placeholder
    @State private var image: UIImage?
    @State private var loadedURL: URL?

    public init(url: URL?, requireUnmetered:Bool=false, requireFreshAuthorization: Bool = false, onFailure: (() -> Void)? = nil,
                loadAuthorized: ((URL) async -> UIImage?)? = nil,
                @ViewBuilder content: @escaping (UIImage) -> Content,
                @ViewBuilder placeholder: @escaping () -> Placeholder) {
        self.url = url
        self.requireFreshAuthorization = requireFreshAuthorization
        self.requireUnmetered=requireUnmetered
        self.onFailure=onFailure
        self.loadAuthorized = loadAuthorized
        self.content = content
        self.placeholder = placeholder
    }

    private struct LoadID: Equatable {
        let urlString: String
        let requireUnmetered: Bool
        let requireFreshAuthorization: Bool
    }

    private var loadID: LoadID {
        LoadID(
            urlString: url?.absoluteString ?? "",
            requireUnmetered: requireUnmetered,
            requireFreshAuthorization: requireFreshAuthorization
        )
    }

    public var body: some View {
        imageContent.task(id: loadID) {
            await loadImage()
        }
    }

    @ViewBuilder
    private var imageContent: some View {
        if let image, loadedURL == url {
            content(image)
        } else {
            placeholder()
        }
    }

    @MainActor
    private func loadImage() async {
        guard let url else {
            image = nil
            onFailure?()
            return
        }
        image = nil
        let fetched: UIImage?
        if let loadAuthorized {
            fetched = await loadAuthorized(url)
        } else {
            fetched = await PulseMediaFetch.fetch(
                url,
                requireUnmetered: requireUnmetered,
                requireFreshAuthorization: requireFreshAuthorization
            )
        }
        if !Task.isCancelled {
            loadedURL = url
            image = fetched
            if fetched == nil { onFailure?() }
        }
    }
}

/// R45 re-audit: the fetch helpers live on a NON-generic namespace enum -
/// referencing a static member directly on the generic `PulseMediaImage`
/// struct leaves Placeholder/Content uninferred (CI round 1 of this round).
public enum PulseMediaFetch {
    // A shared transport for protected chat and story photos, but never a shared URL
    // cache. Each presentation must reach the server's current access check.
    private static let freshPhotoSession: URLSession = {
        #if DEBUG && targetEnvironment(simulator)
        if PulseReferenceFixture.enabled { return PulseReferenceFixture.session }
        #endif
        let configuration = URLSessionConfiguration.ephemeral
        configuration.urlCache = nil
        configuration.requestCachePolicy = .reloadIgnoringLocalCacheData
        configuration.httpCookieStorage = nil
        configuration.urlCredentialStorage = nil
        return URLSession(configuration: configuration)
    }()

    public static func fetch(_ url: URL, requireUnmetered: Bool = false, requireFreshAuthorization: Bool = false) async -> UIImage? {
        var request = authorizedRequest(for: url)
        if requireFreshAuthorization {
            request.cachePolicy = .reloadIgnoringLocalCacheData
            request.setValue("no-cache, no-store", forHTTPHeaderField: "Cache-Control")
        }
        if requireUnmetered{
            request.allowsExpensiveNetworkAccess=false
            request.allowsConstrainedNetworkAccess=false
        }
        let transport = requireFreshAuthorization ? freshPhotoSession : URLSession.shared
        guard let (data, response) = try? await transport.data(for: request),
              let http = response as? HTTPURLResponse, (200..<300).contains(http.statusCode) else { return nil }
        return UIImage(data: data)
    }

    /// R45 re-audit: build the request with the bearer token attached ONLY
    /// when the URL targets the configured gateway origin (scheme + host +
    /// port). Shared by every authenticated media surface, including callers
    /// that need their own URLSession configuration (SingleUsePhoto keeps an
    /// ephemeral no-cache client so view-once bytes never hit the shared URL
    /// cache).
    public static func authorizedRequest(for url: URL) -> URLRequest {
        var request = URLRequest(url: url)
        request.timeoutInterval = 30
        let gateway = PulseEndpoints.gatewayURL
        if let token = PulseKeychain.shared.loadSessionToken(), !token.isEmpty,
           url.scheme == gateway.scheme, url.host == gateway.host, url.port == gateway.port {
            request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        return request
    }
}
