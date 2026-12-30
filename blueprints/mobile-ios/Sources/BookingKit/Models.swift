import Foundation

public enum Role: String, Codable, Sendable, Equatable {
    case customer
    case staff
}

public struct User: Codable, Sendable, Equatable, Identifiable {
    public let id: String
    public let name: String
    public let email: String
    public let role: Role

    public init(id: String, name: String, email: String, role: Role) {
        self.id = id
        self.name = name
        self.email = email
        self.role = role
    }
}

public struct Service: Codable, Sendable, Equatable, Identifiable {
    public let id: String
    public let name: String
    public let durationMinutes: Int
    public let priceCents: Int
    public let active: Bool

    public init(id: String, name: String, durationMinutes: Int, priceCents: Int, active: Bool) {
        self.id = id
        self.name = name
        self.durationMinutes = durationMinutes
        self.priceCents = priceCents
        self.active = active
    }
}

public struct Staff: Codable, Sendable, Equatable, Identifiable {
    public let id: String
    public let name: String
    public let serviceIds: [String]

    public init(id: String, name: String, serviceIds: [String]) {
        self.id = id
        self.name = name
        self.serviceIds = serviceIds
    }
}

public enum BookingStatus: String, Codable, Sendable, CaseIterable {
    case pending
    case confirmed
    case declined
    case cancelled
}

public struct Booking: Codable, Sendable, Equatable, Identifiable {
    public let id: String
    public let customerId: String
    public let serviceId: String
    public let staffId: String
    public let startsAt: String
    public let endsAt: String
    public let status: BookingStatus
    public let notes: String
    public let createdAt: String
    public let updatedAt: String

    public init(
        id: String,
        customerId: String,
        serviceId: String,
        staffId: String,
        startsAt: String,
        endsAt: String,
        status: BookingStatus,
        notes: String,
        createdAt: String,
        updatedAt: String
    ) {
        self.id = id
        self.customerId = customerId
        self.serviceId = serviceId
        self.staffId = staffId
        self.startsAt = startsAt
        self.endsAt = endsAt
        self.status = status
        self.notes = notes
        self.createdAt = createdAt
        self.updatedAt = updatedAt
    }
}

public struct AuthResponse: Codable, Sendable, Equatable {
    public let user: User
    public let token: String

    public init(user: User, token: String) {
        self.user = user
        self.token = token
    }
}

public struct UserEnvelope: Codable, Sendable, Equatable {
    public let user: User
}

public struct ServicesEnvelope: Codable, Sendable, Equatable {
    public let services: [Service]
}

public struct ServiceEnvelope: Codable, Sendable, Equatable {
    public let service: Service
}

public struct StaffEnvelope: Codable, Sendable, Equatable {
    public let staff: [Staff]
}

public struct StaffMemberEnvelope: Codable, Sendable, Equatable {
    public let staff: Staff
}

public struct BookingsEnvelope: Codable, Sendable, Equatable {
    public let bookings: [Booking]
}

public struct BookingEnvelope: Codable, Sendable, Equatable {
    public let booking: Booking
}

public struct AvailabilityResponse: Codable, Sendable, Equatable {
    public let date: String
    public let serviceId: String
    public let staffId: String
    public let slots: [String]
}

public struct APIErrorBody: Codable, Sendable, Equatable {
    public let error: String
    public let code: String
}

public enum BookingClientError: Error, Equatable, Sendable {
    case api(status: Int, code: String, message: String)
    case invalidResponse
    case transport(String)
    case encoding(String)
}
