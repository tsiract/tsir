import Foundation

public enum BookingValidation {
    public static func normalizedName(_ value: String) -> String? {
        let trimmed = value.trimmingCharacters(in: .whitespacesAndNewlines)
        guard (1...100).contains(trimmed.count) else { return nil }
        return trimmed
    }

    public static func normalizedEmail(_ value: String) -> String? {
        let trimmed = value.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        guard trimmed.count <= 254 else { return nil }
        let parts = trimmed.split(separator: "@", omittingEmptySubsequences: false)
        guard parts.count == 2, !parts[0].isEmpty else { return nil }
        let domain = String(parts[1])
        guard domain.contains("."), !domain.hasPrefix("."), !domain.hasSuffix(".") else { return nil }
        guard !trimmed.contains(" ") else { return nil }
        return trimmed
    }

    public static func isValidPassword(_ value: String) -> Bool {
        let count = value.count
        return (8...200).contains(count)
    }

    public static func serviceName(_ value: String) -> String? {
        let trimmed = value.trimmingCharacters(in: .whitespacesAndNewlines)
        guard (1...100).contains(trimmed.count) else { return nil }
        return trimmed
    }

    public static func isValidDuration(_ minutes: Int) -> Bool {
        (15...480).contains(minutes)
    }

    public static func isValidPrice(_ cents: Int) -> Bool {
        (0...10_000_000).contains(cents)
    }

    public static func isValidNotes(_ value: String) -> Bool {
        value.count <= 500
    }
}

public enum BookingRules {
    private static let utc = TimeZone(secondsFromGMT: 0)!

    public static func parseUTC(_ value: String) -> Date? {
        let plain = ISO8601DateFormatter()
        plain.formatOptions = [.withInternetDateTime]
        if let date = plain.date(from: value) {
            return date
        }
        let fractional = ISO8601DateFormatter()
        fractional.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        return fractional.date(from: value)
    }

    public static func formatUTC(_ date: Date) -> String {
        let formatter = ISO8601DateFormatter()
        formatter.formatOptions = [.withInternetDateTime]
        formatter.timeZone = utc
        return formatter.string(from: date)
    }

    public static func isFuture(_ startsAt: String, now: Date = Date()) -> Bool {
        guard let date = parseUTC(startsAt) else { return false }
        return date > now
    }

    public static func canCancel(startsAt: String, now: Date = Date()) -> Bool {
        guard let date = parseUTC(startsAt) else { return false }
        return date.timeIntervalSince(now) > 24 * 60 * 60
    }

    public static func canTransition(
        from current: BookingStatus,
        to next: BookingStatus,
        actor: Role
    ) -> Bool {
        switch (current, next, actor) {
        case (.pending, .confirmed, .staff), (.pending, .declined, .staff):
            return true
        case (.pending, .cancelled, .customer), (.confirmed, .cancelled, .customer):
            return true
        default:
            return false
        }
    }

    /// Slots are generated in UTC from 09:00 to 17:00 in 30-minute steps.
    /// A slot is excluded when the service does not fit before 17:00 or overlaps busy ranges.
    public static func slots(
        for date: Date,
        durationMinutes: Int,
        busy: [(start: Date, end: Date)]
    ) -> [Date] {
        guard durationMinutes > 0 else { return [] }
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = utc
        let components = calendar.dateComponents([.year, .month, .day], from: date)
        guard let dayStart = calendar.date(from: DateComponents(
            year: components.year,
            month: components.month,
            day: components.day,
            hour: 9,
            minute: 0,
            second: 0
        )) else { return [] }
        guard let dayEnd = calendar.date(from: DateComponents(
            year: components.year,
            month: components.month,
            day: components.day,
            hour: 17,
            minute: 0,
            second: 0
        )) else { return [] }

        var result: [Date] = []
        let step = 30 * 60
        let length = durationMinutes * 60
        var start = dayStart
        while start.timeIntervalSince(dayEnd) < 0 {
            let end = start.addingTimeInterval(TimeInterval(length))
            if end <= dayEnd {
                let conflicts = busy.contains { item in
                    start < item.end && item.start < end
                }
                if !conflicts {
                    result.append(start)
                }
            }
            start = start.addingTimeInterval(TimeInterval(step))
        }
        return result
    }
}
