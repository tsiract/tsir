import Foundation
@testable import BookingKit
#if canImport(Darwin)
import Darwin
#else
import Glibc
#endif

var failures = 0
var checks = 0

@MainActor
func expect(_ condition: Bool, _ message: String, file: StaticString = #fileID, line: UInt = #line) {
    checks += 1
    if !condition {
        failures += 1
        FileHandle.standardError.write(Data("FAIL  \(file):\(line) \(message)\n".utf8))
    }
}

@MainActor
func testValidation() {
    expect(BookingValidation.normalizedName("  Salon  ") == "Salon", "trim name")
    expect(BookingValidation.normalizedName("   ") == nil, "reject blank name")
    expect(BookingValidation.normalizedEmail("  Staff@Example.Test ") == "staff@example.test", "normalize email")
    expect(BookingValidation.normalizedEmail("not-an-email") == nil, "reject invalid email")
    expect(BookingValidation.normalizedEmail("a@b") == nil, "reject email without dotted domain")
    expect(BookingValidation.isValidPassword("password123"), "accept valid password")
    expect(!BookingValidation.isValidPassword("short"), "reject short password")
    expect(BookingValidation.isValidDuration(15), "accept minimum duration")
    expect(BookingValidation.isValidDuration(480), "accept maximum duration")
    expect(!BookingValidation.isValidDuration(14), "reject duration below minimum")
    expect(!BookingValidation.isValidDuration(481), "reject duration above maximum")
    expect(BookingValidation.isValidPrice(0), "accept zero price")
    expect(BookingValidation.isValidPrice(10_000_000), "accept maximum price")
    expect(!BookingValidation.isValidPrice(10_000_001), "reject price above maximum")
    expect(BookingValidation.isValidNotes(String(repeating: "a", count: 500)), "accept 500-char notes")
    expect(!BookingValidation.isValidNotes(String(repeating: "a", count: 501)), "reject 501-char notes")
}

@MainActor
func testBookingStatusTransitions() {
    expect(BookingRules.canTransition(from: .pending, to: .confirmed, actor: .staff), "staff confirms")
    expect(BookingRules.canTransition(from: .pending, to: .declined, actor: .staff), "staff declines")
    expect(!BookingRules.canTransition(from: .confirmed, to: .declined, actor: .staff), "cannot decline confirmed")
    expect(!BookingRules.canTransition(from: .pending, to: .confirmed, actor: .customer), "customer cannot confirm")
    expect(BookingRules.canTransition(from: .pending, to: .cancelled, actor: .customer), "customer cancels pending")
    expect(BookingRules.canTransition(from: .confirmed, to: .cancelled, actor: .customer), "customer cancels confirmed")
    expect(!BookingRules.canTransition(from: .declined, to: .cancelled, actor: .customer), "cannot cancel declined")
    expect(!BookingRules.canTransition(from: .cancelled, to: .pending, actor: .staff), "cannot reopen cancelled")
}

@MainActor
func testCancelWindowAndFutureCheck() {
    let now = BookingRules.parseUTC("2026-12-01T10:00:00Z")!
    expect(!BookingRules.canCancel(startsAt: "2026-12-02T10:00:00Z", now: now), "exactly 24 hours cannot cancel")
    expect(BookingRules.canCancel(startsAt: "2026-12-02T10:00:01Z", now: now), "over 24 hours can cancel")
    expect(BookingRules.isFuture("2026-12-01T10:00:01Z", now: now), "future start accepted")
    expect(!BookingRules.isFuture("2026-12-01T09:59:59Z", now: now), "past start rejected")
    expect(BookingRules.parseUTC("not-a-date") == nil, "invalid timestamp rejected")
}

@MainActor
func testSlots() {
    let date = BookingRules.parseUTC("2026-12-01T12:00:00Z")!
    let busy: [(start: Date, end: Date)] = [(
        start: BookingRules.parseUTC("2026-12-01T09:30:00Z")!,
        end: BookingRules.parseUTC("2026-12-01T10:15:00Z")!
    )]
    let labels = BookingRules.slots(for: date, durationMinutes: 60, busy: busy).map(BookingRules.formatUTC)
    expect(labels.first == "2026-12-01T10:30:00Z", "first free slot after overlap")
    expect(labels.last == "2026-12-01T16:00:00Z", "last 60-minute slot ends by 17:00")
    expect(labels.count == 12, "30-minute step count excludes overlap and late start")
    expect(!labels.contains("2026-12-01T16:30:00Z"), "16:30 does not fit 60 minutes")

    let long = BookingRules.slots(for: date, durationMinutes: 120, busy: []).map(BookingRules.formatUTC)
    expect(long.first == "2026-12-01T09:00:00Z", "two-hour service starts at 09:00 UTC")
    expect(long.last == "2026-12-01T15:00:00Z", "two-hour service last start at 15:00 UTC")
    expect(long.count == 13, "two-hour service slot count")
}

@MainActor
func testClient() async throws {
    let user = User(id: "u1", name: "Staff", email: "staff@example.test", role: .staff)
    let booking = Booking(
        id: "b1",
        customerId: "c1",
        serviceId: "s1",
        staffId: "st1",
        startsAt: "2026-12-01T10:00:00Z",
        endsAt: "2026-12-01T10:30:00Z",
        status: .pending,
        notes: "",
        createdAt: "2026-11-30T10:00:00Z",
        updatedAt: "2026-11-30T10:00:00Z"
    )
    let received = LockedBox<URLRequest>()
    let client = BookingClient(
        baseURL: URL(string: "http://127.0.0.1:8080")!,
        tokenProvider: { "secret-token" },
        transport: { request in
            received.set(request)
            let data: Data
            if request.httpMethod == "PATCH" {
                data = try JSONEncoder().encode(BookingEnvelope(booking: booking))
            } else {
                data = try JSONEncoder().encode(UserEnvelope(user: user))
            }
            let response = HTTPURLResponse(
                url: request.url!,
                statusCode: 200,
                httpVersion: nil,
                headerFields: ["Content-Type": "application/json"]
            )!
            return (data, response)
        }
    )

    let me = try await client.me()
    expect(me == user, "decode current user")
    expect(received.get()?.value(forHTTPHeaderField: "Authorization") == "Bearer secret-token", "bearer header")
    expect(received.get()?.url?.path == "/api/me", "me path")

    let updated = try await client.updateBookingStatus(id: "b1", status: .confirmed)
    expect(updated == booking, "decode booking update")
    expect(received.get()?.httpMethod == "PATCH", "status method")
    expect(received.get()?.url?.path == "/api/bookings/b1/status", "status path")

    let conflict = BookingClient(
        baseURL: URL(string: "http://127.0.0.1:8080")!,
        transport: { request in
            let data = try JSONEncoder().encode(APIErrorBody(error: "Email exists", code: "CONFLICT"))
            let response = HTTPURLResponse(url: request.url!, statusCode: 409, httpVersion: nil, headerFields: nil)!
            return (data, response)
        }
    )
    var caught: BookingClientError?
    do {
        _ = try await conflict.login(email: "a@b.test", password: "password123")
    } catch let error as BookingClientError {
        caught = error
    }
    expect(caught == .api(status: 409, code: "CONFLICT", message: "Email exists"), "map API error")

    let logout = BookingClient(
        baseURL: URL(string: "http://127.0.0.1:8080")!,
        tokenProvider: { "token" },
        transport: { request in
            let response = HTTPURLResponse(url: request.url!, statusCode: 204, httpVersion: nil, headerFields: nil)!
            return (Data(), response)
        }
    )
    try await logout.logout()
}

@MainActor
func testTokenStore() throws {
    let store = InMemoryTokenStore()
    expect(try store.load() == nil, "empty token store")
    try store.save("token-1")
    expect(try store.load() == "token-1", "saved token loads")
    try store.delete()
    expect(try store.load() == nil, "deleted token is gone")
}

testValidation()
testBookingStatusTransitions()
testCancelWindowAndFutureCheck()
testSlots()
try await testClient()
try testTokenStore()

if failures > 0 {
    FileHandle.standardError.write(Data("FAIL  \(failures) of \(checks) checks failed\n".utf8))
    exit(1)
}
print("PASS  \(checks)/\(checks) BookingKit checks passed")

final class LockedBox<T>: @unchecked Sendable {
    private let lock = NSLock()
    private var value: T?

    func set(_ newValue: T) {
        lock.lock()
        defer { lock.unlock() }
        value = newValue
    }

    func get() -> T? {
        lock.lock()
        defer { lock.unlock() }
        return value
    }
}
