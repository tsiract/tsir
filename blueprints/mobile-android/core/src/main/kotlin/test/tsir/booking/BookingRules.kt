package test.tsir.booking

import java.time.Duration
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneOffset
import java.time.ZonedDateTime

object BookingValidation {
    fun normalizedName(value: String): String? {
        val trimmed = value.trim()
        return trimmed.takeIf { it.length in 1..100 }
    }

    fun normalizedEmail(value: String): String? {
        val trimmed = value.trim().lowercase()
        if (trimmed.length > 254 || trimmed.any { it.isWhitespace() }) return null
        val at = trimmed.indexOf('@')
        if (at <= 0 || at != trimmed.lastIndexOf('@')) return null
        val domain = trimmed.substring(at + 1)
        if (!domain.contains('.') || domain.startsWith('.') || domain.endsWith('.')) return null
        return trimmed
    }

    fun isValidPassword(value: String): Boolean = value.length in 8..200

    fun serviceName(value: String): String? {
        val trimmed = value.trim()
        return trimmed.takeIf { it.length in 1..100 }
    }

    fun isValidDuration(minutes: Int): Boolean = minutes in 15..480

    fun isValidPrice(cents: Int): Boolean = cents in 0..10_000_000

    fun isValidNotes(value: String): Boolean = value.length <= 500
}

object BookingRules {
    fun parseInstant(value: String): Instant? = try {
        Instant.parse(value)
    } catch (_: Exception) {
        null
    }

    fun isFuture(startsAt: String, now: Instant = Instant.now()): Boolean =
        parseInstant(startsAt)?.isAfter(now) == true

    fun canCancel(startsAt: String, now: Instant = Instant.now()): Boolean {
        val start = parseInstant(startsAt) ?: return false
        return Duration.between(now, start).seconds > 24 * 60 * 60
    }

    fun canTransition(from: BookingStatus, to: BookingStatus, actor: Role): Boolean = when {
        actor == Role.STAFF && from == BookingStatus.PENDING && to == BookingStatus.CONFIRMED -> true
        actor == Role.STAFF && from == BookingStatus.PENDING && to == BookingStatus.DECLINED -> true
        actor == Role.CUSTOMER && from == BookingStatus.PENDING && to == BookingStatus.CANCELLED -> true
        actor == Role.CUSTOMER && from == BookingStatus.CONFIRMED && to == BookingStatus.CANCELLED -> true
        else -> false
    }

    /**
     * Slots are generated in UTC from 09:00 to 17:00 in 30-minute steps.
     * A slot is excluded when the service does not fit before 17:00 or overlaps a busy range.
     */
    fun slots(
        date: LocalDate,
        durationMinutes: Int,
        busy: List<Pair<Instant, Instant>>,
    ): List<Instant> {
        if (durationMinutes <= 0) return emptyList()
        val dayStart = date.atTime(9, 0).atOffset(ZoneOffset.UTC).toInstant()
        val dayEnd = date.atTime(17, 0).atOffset(ZoneOffset.UTC).toInstant()
        val length = Duration.ofMinutes(durationMinutes.toLong())
        val result = mutableListOf<Instant>()
        var start = dayStart
        while (start.isBefore(dayEnd)) {
            val end = start.plus(length)
            if (!end.isAfter(dayEnd)) {
                val conflict = busy.any { (busyStart, busyEnd) ->
                    start.isBefore(busyEnd) && busyStart.isBefore(end)
                }
                if (!conflict) result.add(start)
            }
            start = start.plus(Duration.ofMinutes(30))
        }
        return result
    }

    fun startOfUtcDay(date: LocalDate): Instant =
        ZonedDateTime.of(date.atTime(9, 0), ZoneOffset.UTC).toInstant()
}
