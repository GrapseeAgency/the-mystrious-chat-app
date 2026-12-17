@preconcurrency import CoreLocation
import SwiftUI
import UIKit

/// A short, separate and explicitly requested scan. Ordinary chosen-region
/// results never enter this model and are not offered as a GPS substitute.
@MainActor
struct ApproximateNearbyPanel: View {
    @ObservedObject var session:PulseSession
    let api:PulseAPIClient
    let epoch:UUID
    let revision:Int64
    let holdsRegion:@MainActor () -> Bool
    let onProfile:@MainActor (AnuxeveDiscoveryPerson) -> Void
    @Environment(\.scenePhase) private var phase
    @ObservedObject private var appLock = PulseAppLock.shared
    @StateObject private var model = ApproximateNearbyModel()

    private var admitted:Bool {
        phase == .active && !appLock.needsLock && session.isForeground && session.ready &&
            session.sessionGeneration == epoch && session.viewer?.id == api.userId && session.api.userId == api.userId &&
            session.api.baseURL == api.baseURL && session.api.authToken == api.authToken &&
            api.authToken?.isEmpty == false && holdsRegion()
    }
    var body:some View {
        Group {
            if admitted,model.isAvailable {
                VStack(alignment:.leading,spacing:8) {
                    Text("Approximate Nearby").font(.subheadline.weight(.semibold)).accessibilityAddTraits(.isHeader)
                    Text("Optional: look for people who also started a search in this broad area. Your exact position is not sent. The search ends within 90 seconds and does not change your saved region.")
                        .font(.caption).foregroundStyle(.secondary)
                    if model.busy {
                        Button("Stop approximate search",role:.destructive) { model.stop(reload:true) }
                    } else {
                        Button("Start approximate search") { if admitted { model.start() } }
                            .buttonStyle(.borderedProminent).disabled(!model.canStart)
                    }
                    if let message = model.message { Text(message).font(.caption).accessibilityAddTraits(.updatesFrequently) }
                    let people = model.visiblePeople
                    if !people.isEmpty {
                        ForEach(people) { person in
                            Button {
                                if admitted { model.review(person.id,onProfile:onProfile) }
                            } label: {
                                HStack(spacing:8) {
                                    RowAvatar(name:person.name,colorName:person.color,size:28)
                                    VStack(alignment:.leading,spacing:2) {
                                        Text(person.name)
                                        if let handle=person.username { Text("@"+handle).font(.caption).foregroundStyle(.secondary) }
                                    }
                                    Spacer(minLength:4)
                                }.frame(minHeight:44).contentShape(Rectangle())
                            }.buttonStyle(.plain).disabled(model.reviewing)
                        }
                    } else if model.hasFreshPage {
                        Text("No results to show right now.").font(.caption)
                    }
                }
                .padding(12)
                .frame(maxWidth:.infinity,alignment:.leading)
                .background(.thinMaterial,in:RoundedRectangle(cornerRadius:12))
            }
        }
        .task(id: admitted) {
            guard admitted else { return }
            await model.activate(api:api,revision:revision,owns:{ admitted })
        }
        .onChange(of: admitted) { _,active in if !active { model.close() } }
        .onDisappear { model.close() }
    }
}

@MainActor
private final class ApproximateNearbyModel:NSObject,ObservableObject,CLLocationManagerDelegate {
    @Published private(set) var isAvailable = false
    @Published private(set) var message:String?
    @Published private var capability:NearbyLiveCapability?
    @Published private var current:NearbyLiveAttempt?
    @Published private var page:NearbyLivePage?
    @Published private(set) var reviewing = false

    private var client:PulseAPIClient?
    private var configuredRevision:Int64?
    private var holdsScope:(@MainActor () -> Bool)?
    private var scope = UUID()
    private var locator:CLLocationManager?
    private var fixRequestedAt:Date?
    private var sentStart = false
    private var lease:NearbyLiveStart?
    private var leaseDeadline:ContinuousClock.Instant?
    private var pageDeadline:ContinuousClock.Instant?
    private var requestTask:Task<Void,Never>?
    private var leaseTimer:Task<Void,Never>?
    private var pageTimer:Task<Void,Never>?
    private var locationTimer:Task<Void,Never>?
    private var profileTask:Task<Void,Never>?
    private var pageFence = UUID()
    private var mode:Mode = .idle

    private enum Mode:Equatable { case idle, authorizing, locating, starting, live }
    var busy:Bool { current != nil }
    var canStart:Bool { capability != nil && current == nil }
    var hasFreshPage:Bool {
        guard let attempt=current,let deadline=pageDeadline,deadline>ContinuousClock().now else { return false }
        return ownsLive(attempt) && page != nil
    }
    var visiblePeople:[AnuxeveDiscoveryPerson] { hasFreshPage ? page?.people ?? [] : [] }

    func activate(api:PulseAPIClient,revision:Int64,owns:@escaping @MainActor () -> Bool) async {
        close()
        client=api;configuredRevision=revision;holdsScope=owns
        await readCapability(scope:scope)
    }
    func close() {
        stop(reload:false)
        scope=UUID();client=nil;configuredRevision=nil;holdsScope=nil
        isAvailable=false;capability=nil;message=nil
    }
    private var qualified:Bool {
        UIApplication.shared.applicationState == .active && !PulseAppLock.shared.needsLock &&
        holdsScope?() == true
    }
    private func readCapability(scope stamp:UUID) async {
        guard qualified,scope == stamp,let client,let revision=configuredRevision else { return }
        capability=nil
        do {
            let read=try await client.nearbyLiveCapability(revision:revision)
            guard !Task.isCancelled,qualified,scope == stamp else { return }
            capability=read;isAvailable=true
        } catch let failure as PulseAPIClient.Failure where [401,403,404,409].contains(failure.status ?? 0) {
            if qualified,scope == stamp { isAvailable=false;capability=nil }
        } catch {
            if !Task.isCancelled,qualified,scope == stamp,isAvailable {
                message="Could not confirm availability. Close and reopen Explore to try again."
            }
        }
    }

    func start() {
        guard qualified,current == nil,let capability else { return }
        let purpose=Bundle.main.object(forInfoDictionaryKey:"NSLocationWhenInUseUsageDescription") as? String
        guard purpose?.contains("Approximate Nearby") == true else {
            message="This version can’t ask to use your location for Nearby.";return
        }
        releaseLocation()
        let manager=CLLocationManager()
        locator=manager
        manager.delegate=self
        if manager.authorizationStatus == .notDetermined {
            // The OS prompt may briefly cover this screen. A new deliberate
            // Start is required after permission, not an authorization callback.
            mode = .authorizing
            message="Allow While Using the App, keep Precise Location off, then tap Start again."
            manager.requestWhenInUseAuthorization()
            return
        }
        guard permitted(manager) else {
            releaseLocation()
            message="Allow location while using the app with Precise Location turned off, then tap Start again."
            return
        }
        manager.desiredAccuracy=kCLLocationAccuracyReduced
        let attempt=NearbyLiveAttempt(ownerId:capability.ownerId,revision:capability.revision,generation:capability.generation)
        current=attempt;mode = .locating;fixRequestedAt=Date()
        message="Finding a broad area on this device…"
        manager.requestLocation()
        locationTimer=Task { @MainActor [weak self] in
            do { try await Task.sleep(for:.seconds(12)) } catch { return }
            guard let self,self.current == attempt,self.mode == .locating else { return }
            self.finish("Couldn’t get a recent approximate position. Try again.",reload:false)
        }
    }
    private func permitted(_ manager:CLLocationManager)->Bool {
        manager.authorizationStatus == .authorizedWhenInUse && manager.accuracyAuthorization == .reducedAccuracy
    }
    private func owns(_ attempt:NearbyLiveAttempt)->Bool {
        qualified && current == attempt && locator.map(permitted) == true
    }
    private func ownsLive(_ attempt:NearbyLiveAttempt)->Bool {
        owns(attempt) && (leaseDeadline.map { $0 > ContinuousClock().now } ?? false) && lease != nil
    }
    private func releaseLocation() {
        locator?.delegate=nil
        locator?.stopUpdatingLocation()
        locator=nil;fixRequestedAt=nil
        locationTimer?.cancel();locationTimer=nil
    }

    func locationManagerDidChangeAuthorization(_ manager:CLLocationManager) {
        guard locator === manager else { return }
        if mode == .authorizing {
            if manager.authorizationStatus != .notDetermined {
                mode = .idle;releaseLocation()
                message = permitted(manager) ? "Approximate location is ready. Tap Start to search." :
                    "Allow location while using the app with Precise Location turned off."
            }
        } else if current != nil,!permitted(manager) {
            finish("Location access changed. Approximate Nearby stopped.",reload:true)
        }
    }
    func locationManager(_ manager:CLLocationManager,didUpdateLocations locations:[CLLocation]) {
        guard locator === manager,mode == .locating,let attempt=current,owns(attempt) else { return }
        // The raw reading only exists inside this delegate callback. Neither
        // model state nor the transport accepts raw latitude or longitude.
        guard let request=fixRequestedAt,let last=locations.last,
              last.horizontalAccuracy.isFinite,(0...30_000).contains(last.horizontalAccuracy),
              last.timestamp >= request.addingTimeInterval(-2),
              (-2...20).contains(Date().timeIntervalSince(last.timestamp)),
              let cell=NearbyLiveCell(latitude:last.coordinate.latitude,longitude:last.coordinate.longitude) else {
            finish("No recent approximate position was available for this area.",reload:false);return
        }
        // No acquisition remains active. Keep the delegate only for
        // authorization changes until this signed attempt is retired.
        manager.stopUpdatingLocation()
        locationTimer?.cancel();locationTimer=nil;fixRequestedAt=nil
        mode = .starting;message="Starting the short search…"
        requestTask=Task { @MainActor [weak self] in await self?.begin(attempt,cell:cell) }
    }
    func locationManager(_ manager:CLLocationManager,didFailWithError error:Error) {
        guard locator === manager,mode == .locating,current != nil else { return }
        finish("Couldn’t get an approximate position. Try again.",reload:false)
    }

    private func begin(_ attempt:NearbyLiveAttempt,cell:NearbyLiveCell) async {
        guard let client,!Task.isCancelled,owns(attempt),mode == .starting else { return }
        let started=ContinuousClock().now
        sentStart=true
        do {
            let value=try await client.startNearbyLive(attempt,cell:cell)
            guard !Task.isCancelled,owns(attempt) else {
                if current == attempt { finish(nil,reload:false) }
                return
            }
            let end=started.advanced(by:.milliseconds(value.validForMs))
            guard end>ContinuousClock().now else { finish("The short search already expired.",reload:true);return }
            lease=value;leaseDeadline=end;mode = .live
            message="Approximate search is active."
            leaseTimer=Task { @MainActor [weak self] in
                do { try await ContinuousClock().sleep(until:end,tolerance:.zero) } catch { return }
                guard let self,self.current == attempt,self.leaseDeadline == end else { return }
                self.finish("Approximate search ended.",reload:true)
            }
            while !Task.isCancelled,ownsLive(attempt) {
                if !reviewing { await refreshPage(attempt,generation:value.generation) }
                do { try await Task.sleep(for:.seconds(5)) } catch { return }
            }
        } catch {
            if !Task.isCancelled,current == attempt {
                finish("Could not confirm the start. Approximate Nearby stopped.",reload:true)
            }
        }
    }
    private func refreshPage(_ attempt:NearbyLiveAttempt,generation:Int64) async {
        guard let client,let end=leaseDeadline,ownsLive(attempt) else { return }
        let started=ContinuousClock().now, fence=pageFence
        do {
            let fresh=try await client.nearbyLivePage(attempt,generation:generation)
            guard !Task.isCancelled,ownsLive(attempt),!reviewing,pageFence == fence else { return }
            install(fresh,end:min(end,started.advanced(by:.milliseconds(fresh.displayForMs))),attempt:attempt)
        } catch let failure as PulseAPIClient.Failure where [401,403,404,409].contains(failure.status ?? 0) {
            if !Task.isCancelled,current == attempt,pageFence == fence {
                finish("Approximate search is no longer active.",reload:true)
            }
        } catch {
            // Keep only the previous independently expiring page until its
            // signed deadline. A failed request does not renew anything.
        }
    }
    private func install(_ fresh:NearbyLivePage,end:ContinuousClock.Instant,attempt:NearbyLiveAttempt) {
        guard end>ContinuousClock().now else { return }
        pageDeadline=end;page=fresh
        pageTimer?.cancel()
        pageTimer=Task { @MainActor [weak self] in
            do { try await ContinuousClock().sleep(until:end,tolerance:.zero) } catch { return }
            guard let self,self.current == attempt,self.pageDeadline == end else { return }
            self.page=nil;self.pageDeadline=nil
        }
    }

    func review(_ id:String,onProfile:@escaping @MainActor (AnuxeveDiscoveryPerson) -> Void) {
        guard !reviewing,let attempt=current,let lease,let client,
              visiblePeople.contains(where:{ $0.id == id }) else { return }
        let fence=UUID()
        pageFence=fence;reviewing=true
        profileTask=Task { @MainActor [weak self] in
            guard let self,self.ownsLive(attempt),self.pageFence == fence else { return }
            defer { if self.pageFence == fence { self.reviewing=false;self.profileTask=nil } }
            let started=ContinuousClock().now
            do {
                let fresh=try await client.nearbyLivePage(attempt,generation:lease.generation)
                guard !Task.isCancelled,self.ownsLive(attempt),self.pageFence == fence,
                      let end=self.leaseDeadline else { return }
                let cutoff=min(end,started.advanced(by:.milliseconds(fresh.displayForMs)))
                guard cutoff>ContinuousClock().now else { return }
                self.install(fresh,end:cutoff,attempt:attempt)
                guard let person=fresh.people.first(where:{ $0.id == id }) else {
                    self.message="That person is no longer in this search.";return
                }
                self.profileTask=nil
                self.stop(reload:false)
                onProfile(person)
            } catch let failure as PulseAPIClient.Failure where [401,403,404,409].contains(failure.status ?? 0) {
                if !Task.isCancelled,self.current == attempt,self.pageFence == fence {
                    self.finish("Approximate search is no longer active.",reload:true)
                }
            } catch {
                if !Task.isCancelled,self.ownsLive(attempt),self.pageFence == fence {
                    self.message="Couldn’t confirm this profile. Try again."
                }
            }
        }
    }

    func stop(reload:Bool) {
        finish(busy ? "Approximate search stopped on this device." : nil,reload:reload)
    }
    private func finish(_ detail:String?,reload:Bool) {
        let attempt=current, writer=client, needsStop=sentStart, stamp=scope
        current=nil;sentStart=false;mode = .idle;lease=nil;leaseDeadline=nil
        page=nil;pageDeadline=nil;pageFence=UUID();reviewing=false;message=detail
        releaseLocation()
        requestTask?.cancel();requestTask=nil;profileTask?.cancel();profileTask=nil
        leaseTimer?.cancel();leaseTimer=nil;pageTimer?.cancel();pageTimer=nil
        if needsStop { capability=nil }
        if needsStop || reload {
            Task { @MainActor [weak self] in
                // Use the original capability generation and original account,
                // even if the start reply never arrived or the user signed out.
                if needsStop,let writer,let attempt { try? await writer.stopNearbyLive(attempt) }
                if reload { await self?.readCapability(scope:stamp) }
            }
        }
    }
}
