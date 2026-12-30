import SwiftUI
import BookingKit

@main
struct BookingApp: App {
    @StateObject private var model = AppModel()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(model)
        }
    }
}

@MainActor
final class AppModel: ObservableObject {
    @Published var email = "staff@example.test"
    @Published var password = "password123"
    @Published var name = ""
    @Published var message = ""
    @Published var services: [Service] = []
    @Published var bookings: [Booking] = []
    @Published var signedIn = false

    private let store = KeychainTokenStore()
    private let client: BookingClient

    init() {
        let rawURL = ProcessInfo.processInfo.environment["BOOKING_API_URL"] ?? "http://127.0.0.1:8787"
        let url = URL(string: rawURL) ?? URL(string: "http://127.0.0.1:8787")!
        let store = self.store
        client = BookingClient(
            baseURL: url,
            tokenProvider: {
                try? store.load()
            }
        )
    }

    func login() async {
        do {
            let response = try await client.login(email: email, password: password)
            try store.save(response.token)
            signedIn = true
            message = "Signed in as \(response.user.name)"
            await refresh()
        } catch {
            message = describe(error)
        }
    }

    func register() async {
        do {
            let response = try await client.register(name: name, email: email, password: password)
            try store.save(response.token)
            signedIn = true
            message = "Welcome \(response.user.name)"
            await refresh()
        } catch {
            message = describe(error)
        }
    }

    func refresh() async {
        do {
            services = try await client.services()
            bookings = try await client.bookings()
            message = "Loaded \(services.count) services and \(bookings.count) bookings"
        } catch {
            message = describe(error)
        }
    }

    func signOut() async {
        do {
            try await client.logout()
        } catch {
            // The local token is cleared even if the network call fails or the token expired.
        }
        try? store.delete()
        signedIn = false
        services = []
        bookings = []
        message = "Signed out"
    }

    func cancel(_ booking: Booking) async {
        do {
            _ = try await client.updateBookingStatus(id: booking.id, status: .cancelled)
            await refresh()
        } catch {
            message = describe(error)
        }
    }

    private func describe(_ error: Error) -> String {
        if case BookingClientError.api(let status, let code, let message) = error {
            return "\(status) \(code): \(message)"
        }
        return String(describing: error)
    }
}

struct ContentView: View {
    @EnvironmentObject private var model: AppModel

    var body: some View {
        NavigationStack {
            Form {
                Section("Account") {
                    TextField("Email", text: $model.email)
                        .textContentType(.emailAddress)
                    SecureField("Password", text: $model.password)
                    TextField("Name (registration)", text: $model.name)
                    HStack {
                        Button("Log in") { Task { await model.login() } }
                        Button("Register") { Task { await model.register() } }
                        if model.signedIn {
                            Button("Sign out") { Task { await model.signOut() } }
                        }
                    }
                    Text(model.message)
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }

                if model.signedIn {
                    Section("Services") {
                        if model.services.isEmpty {
                            Text("No services loaded")
                        }
                        ForEach(model.services) { service in
                            VStack(alignment: .leading) {
                                Text(service.name)
                                Text("\(service.durationMinutes) minutes · \(service.priceCents) cents")
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                            }
                        }
                    }
                    Section("Bookings") {
                        if model.bookings.isEmpty {
                            Text("No bookings loaded")
                        }
                        ForEach(model.bookings) { booking in
                            VStack(alignment: .leading) {
                                Text("\(booking.startsAt) · \(booking.status.rawValue)")
                                if booking.status == .pending || booking.status == .confirmed {
                                    Button("Cancel") { Task { await model.cancel(booking) } }
                                }
                            }
                        }
                    }
                    Button("Refresh") { Task { await model.refresh() } }
                }
            }
            .navigationTitle("TSIR Booking")
        }
    }
}
