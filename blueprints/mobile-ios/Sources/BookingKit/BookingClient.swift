import Foundation

public typealias BookingTransport = @Sendable (URLRequest) async throws -> (Data, URLResponse)

public final class BookingClient: Sendable {
    private let baseURL: URL
    private let tokenProvider: @Sendable () -> String?
    private let transport: BookingTransport
    private let session: URLSession

    public init(
        baseURL: URL,
        tokenProvider: @escaping @Sendable () -> String? = { nil },
        transport: BookingTransport? = nil
    ) {
        self.baseURL = baseURL
        self.tokenProvider = tokenProvider
        if let transport {
            self.transport = transport
            self.session = .shared
        } else {
            let configuration = URLSessionConfiguration.ephemeral
            configuration.timeoutIntervalForRequest = 15
            configuration.timeoutIntervalForResource = 30
            let session = URLSession(configuration: configuration)
            self.session = session
            self.transport = { request in
                try await session.data(for: request)
            }
        }
    }

    public func health() async throws -> Bool {
        let data = try await sendNoContent(method: "GET", path: "/api/health", authenticated: false)
        let payload = try JSONDecoder().decode([String: String].self, from: data)
        return payload["status"] == "ok"
    }

    public func register(name: String, email: String, password: String) async throws -> AuthResponse {
        let body = RegisterBody(name: name, email: email, password: password)
        return try await send(method: "POST", path: "/api/auth/register", body: body, authenticated: false)
    }

    public func login(email: String, password: String) async throws -> AuthResponse {
        let body = LoginBody(email: email, password: password)
        return try await send(method: "POST", path: "/api/auth/login", body: body, authenticated: false)
    }

    public func logout() async throws {
        _ = try await sendNoContent(method: "POST", path: "/api/auth/logout")
    }

    public func me() async throws -> User {
        let envelope: UserEnvelope = try await send(method: "GET", path: "/api/me")
        return envelope.user
    }

    public func services(includeInactive: Bool = false) async throws -> [Service] {
        let envelope: ServicesEnvelope = try await send(
            method: "GET",
            path: "/api/services",
            query: includeInactive ? [URLQueryItem(name: "all", value: "1")] : []
        )
        return envelope.services
    }

    public func createService(name: String, durationMinutes: Int, priceCents: Int = 0) async throws -> Service {
        let body = ServiceInput(name: name, durationMinutes: durationMinutes, priceCents: priceCents)
        let envelope: ServiceEnvelope = try await send(method: "POST", path: "/api/services", body: body)
        return envelope.service
    }

    public func updateService(
        id: String,
        name: String? = nil,
        durationMinutes: Int? = nil,
        priceCents: Int? = nil,
        active: Bool? = nil
    ) async throws -> Service {
        let body = ServicePatch(
            name: name,
            durationMinutes: durationMinutes,
            priceCents: priceCents,
            active: active
        )
        let envelope: ServiceEnvelope = try await send(method: "PATCH", path: "/api/services/\(id)", body: body)
        return envelope.service
    }

    public func staffList() async throws -> [Staff] {
        let envelope: StaffEnvelope = try await send(method: "GET", path: "/api/staff")
        return envelope.staff
    }

    public func staffMe() async throws -> Staff {
        let envelope: StaffMemberEnvelope = try await send(method: "GET", path: "/api/staff/me")
        return envelope.staff
    }

    public func setStaffServices(serviceIds: [String]) async throws -> Staff {
        let body = StaffServicesBody(serviceIds: serviceIds)
        let envelope: StaffMemberEnvelope = try await send(method: "PUT", path: "/api/staff/me/services", body: body)
        return envelope.staff
    }

    public func availability(serviceId: String, staffId: String, date: String) async throws -> AvailabilityResponse {
        let query = [
            URLQueryItem(name: "serviceId", value: serviceId),
            URLQueryItem(name: "staffId", value: staffId),
            URLQueryItem(name: "date", value: date),
        ]
        return try await send(method: "GET", path: "/api/availability", query: query, authenticated: false)
    }

    public func createBooking(serviceId: String, staffId: String, startsAt: String, notes: String = "") async throws -> Booking {
        let body = BookingInput(serviceId: serviceId, staffId: staffId, startsAt: startsAt, notes: notes)
        let envelope: BookingEnvelope = try await send(method: "POST", path: "/api/bookings", body: body)
        return envelope.booking
    }

    public func bookings() async throws -> [Booking] {
        let envelope: BookingsEnvelope = try await send(method: "GET", path: "/api/bookings")
        return envelope.bookings
    }

    public func booking(id: String) async throws -> Booking {
        let envelope: BookingEnvelope = try await send(method: "GET", path: "/api/bookings/\(id)")
        return envelope.booking
    }

    public func updateBookingStatus(id: String, status: BookingStatus) async throws -> Booking {
        let body = StatusBody(status: status)
        let envelope: BookingEnvelope = try await send(
            method: "PATCH",
            path: "/api/bookings/\(id)/status",
            body: body
        )
        return envelope.booking
    }

    private func makeRequest(
        method: String,
        path: String,
        query: [URLQueryItem] = [],
        bodyData: Data? = nil,
        authenticated: Bool
    ) throws -> URLRequest {
        guard var components = URLComponents(url: baseURL, resolvingAgainstBaseURL: false) else {
            throw BookingClientError.invalidResponse
        }
        components.path = path
        if !query.isEmpty {
            components.queryItems = query
        }
        guard let url = components.url else {
            throw BookingClientError.invalidResponse
        }
        var request = URLRequest(url: url)
        request.httpMethod = method
        request.setValue("application/json", forHTTPHeaderField: "Accept")
        if let bodyData {
            request.httpBody = bodyData
            request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        }
        if authenticated, let token = tokenProvider() {
            request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        return request
    }

    private func send<T: Decodable>(
        method: String,
        path: String,
        query: [URLQueryItem] = [],
        authenticated: Bool = true
    ) async throws -> T {
        let data = try await sendRaw(
            method: method,
            path: path,
            query: query,
            bodyData: nil,
            authenticated: authenticated
        )
        do {
            return try JSONDecoder().decode(T.self, from: data)
        } catch {
            throw BookingClientError.invalidResponse
        }
    }

    private func send<T: Decodable, Body: Encodable>(
        method: String,
        path: String,
        query: [URLQueryItem] = [],
        body: Body,
        authenticated: Bool = true
    ) async throws -> T {
        let bodyData: Data
        do {
            bodyData = try JSONEncoder().encode(body)
        } catch {
            throw BookingClientError.encoding(String(describing: error))
        }
        let data = try await sendRaw(
            method: method,
            path: path,
            query: query,
            bodyData: bodyData,
            authenticated: authenticated
        )
        do {
            return try JSONDecoder().decode(T.self, from: data)
        } catch {
            throw BookingClientError.invalidResponse
        }
    }

    private func sendNoContent(
        method: String,
        path: String,
        query: [URLQueryItem] = [],
        authenticated: Bool = true
    ) async throws -> Data {
        try await sendRaw(
            method: method,
            path: path,
            query: query,
            bodyData: nil,
            authenticated: authenticated
        )
    }

    private func sendRaw(
        method: String,
        path: String,
        query: [URLQueryItem],
        bodyData: Data?,
        authenticated: Bool
    ) async throws -> Data {
        let request = try makeRequest(
            method: method,
            path: path,
            query: query,
            bodyData: bodyData,
            authenticated: authenticated
        )
        let data: Data
        let response: URLResponse
        do {
            (data, response) = try await transport(request)
        } catch {
            throw BookingClientError.transport(String(describing: error))
        }
        guard let http = response as? HTTPURLResponse else {
            throw BookingClientError.invalidResponse
        }
        guard (200..<300).contains(http.statusCode) else {
            if let payload = try? JSONDecoder().decode(APIErrorBody.self, from: data) {
                throw BookingClientError.api(
                    status: http.statusCode,
                    code: payload.code,
                    message: payload.error
                )
            }
            throw BookingClientError.api(
                status: http.statusCode,
                code: "HTTP_\(http.statusCode)",
                message: "Request failed"
            )
        }
        return data
    }
}

private struct RegisterBody: Encodable, Sendable {
    let name: String
    let email: String
    let password: String
}

private struct LoginBody: Encodable, Sendable {
    let email: String
    let password: String
}

private struct ServiceInput: Encodable, Sendable {
    let name: String
    let durationMinutes: Int
    let priceCents: Int
}

private struct ServicePatch: Encodable, Sendable {
    let name: String?
    let durationMinutes: Int?
    let priceCents: Int?
    let active: Bool?
}

private struct StaffServicesBody: Encodable, Sendable {
    let serviceIds: [String]
}

private struct BookingInput: Encodable, Sendable {
    let serviceId: String
    let staffId: String
    let startsAt: String
    let notes: String
}

private struct StatusBody: Encodable, Sendable {
    let status: BookingStatus
}
