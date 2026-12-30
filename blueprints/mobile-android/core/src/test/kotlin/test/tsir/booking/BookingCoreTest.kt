package test.tsir.booking

import com.sun.net.httpserver.HttpServer
import java.net.InetSocketAddress
import java.nio.charset.StandardCharsets
import java.time.Instant
import java.time.LocalDate
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith
import kotlin.test.assertFalse
import kotlin.test.assertNull
import kotlin.test.assertTrue

class BookingCoreTest {
    @Test
    fun validationMatchesContract() {
        assertEquals("Salon", BookingValidation.normalizedName("  Salon  "))
        assertNull(BookingValidation.normalizedName("   "))
        assertEquals("staff@example.test", BookingValidation.normalizedEmail("  Staff@Example.Test "))
        assertNull(BookingValidation.normalizedEmail("not-an-email"))
        assertNull(BookingValidation.normalizedEmail("a@b"))
        assertTrue(BookingValidation.isValidPassword("password123"))
        assertFalse(BookingValidation.isValidPassword("short"))
        assertTrue(BookingValidation.isValidDuration(15))
        assertTrue(BookingValidation.isValidDuration(480))
        assertFalse(BookingValidation.isValidDuration(14))
        assertFalse(BookingValidation.isValidDuration(481))
        assertTrue(BookingValidation.isValidPrice(0))
        assertTrue(BookingValidation.isValidPrice(10_000_000))
        assertFalse(BookingValidation.isValidPrice(10_000_001))
        assertTrue(BookingValidation.isValidNotes("a".repeat(500)))
        assertFalse(BookingValidation.isValidNotes("a".repeat(501)))
    }

    @Test
    fun statusTransitions() {
        assertTrue(BookingRules.canTransition(BookingStatus.PENDING, BookingStatus.CONFIRMED, Role.STAFF))
        assertTrue(BookingRules.canTransition(BookingStatus.PENDING, BookingStatus.DECLINED, Role.STAFF))
        assertFalse(BookingRules.canTransition(BookingStatus.CONFIRMED, BookingStatus.DECLINED, Role.STAFF))
        assertFalse(BookingRules.canTransition(BookingStatus.PENDING, BookingStatus.CONFIRMED, Role.CUSTOMER))
        assertTrue(BookingRules.canTransition(BookingStatus.PENDING, BookingStatus.CANCELLED, Role.CUSTOMER))
        assertTrue(BookingRules.canTransition(BookingStatus.CONFIRMED, BookingStatus.CANCELLED, Role.CUSTOMER))
        assertFalse(BookingRules.canTransition(BookingStatus.DECLINED, BookingStatus.CANCELLED, Role.CUSTOMER))
        assertFalse(BookingRules.canTransition(BookingStatus.CANCELLED, BookingStatus.PENDING, Role.STAFF))
    }

    @Test
    fun cancelWindowAndFutureCheck() {
        val now = Instant.parse("2026-12-01T10:00:00Z")
        assertFalse(BookingRules.canCancel("2026-12-02T10:00:00Z", now))
        assertTrue(BookingRules.canCancel("2026-12-02T10:00:01Z", now))
        assertTrue(BookingRules.isFuture("2026-12-01T10:00:01Z", now))
        assertFalse(BookingRules.isFuture("2026-12-01T09:59:59Z", now))
        assertNull(BookingRules.parseInstant("not-a-date"))
    }

    @Test
    fun slotsUseUtcWindowAndExcludeOverlaps() {
        val date = LocalDate.parse("2026-12-01")
        val busy = listOf(
            Instant.parse("2026-12-01T09:30:00Z") to Instant.parse("2026-12-01T10:15:00Z"),
        )
        val slots = BookingRules.slots(date, 60, busy)
        assertEquals(Instant.parse("2026-12-01T10:30:00Z"), slots.first())
        assertEquals(Instant.parse("2026-12-01T16:00:00Z"), slots.last())
        assertEquals(12, slots.size)
        assertFalse(slots.contains(Instant.parse("2026-12-01T16:30:00Z")))
    }

    @Test
    fun slotsRequireServiceToFitBefore1730() {
        val date = LocalDate.parse("2026-12-01")
        val slots = BookingRules.slots(date, 120, emptyList())
        assertEquals(Instant.parse("2026-12-01T09:00:00Z"), slots.first())
        assertEquals(Instant.parse("2026-12-01T15:00:00Z"), slots.last())
        assertEquals(13, slots.size)
    }

    @Test
    fun apiClientSendsBearerTokenAndDecodesBooking() {
        val user = User("u1", "Staff", "staff@example.test", Role.STAFF)
        val booking = Booking(
            "b1",
            "c1",
            "s1",
            "st1",
            "2026-12-01T10:00:00Z",
            "2026-12-01T10:30:00Z",
            BookingStatus.PENDING,
            "",
            "2026-11-30T10:00:00Z",
            "2026-11-30T10:00:00Z",
        )
        var seenAuth: String? = null
        var seenPath: String? = null
        var seenMethod: String? = null
        val server = HttpServer.create(InetSocketAddress("127.0.0.1", 0), 0)
        server.createContext("/") { exchange ->
            seenAuth = exchange.requestHeaders.getFirst("Authorization")
            seenPath = exchange.requestURI.path
            seenMethod = exchange.requestMethod
            val payload = if (exchange.requestURI.path.endsWith("/status")) {
                JsonFixtures.bookingEnvelope
            } else {
                JsonFixtures.userEnvelope
            }
            val bytes = payload.toByteArray(StandardCharsets.UTF_8)
            exchange.responseHeaders.add("Content-Type", "application/json")
            exchange.sendResponseHeaders(200, bytes.size.toLong())
            exchange.responseBody.use { it.write(bytes) }
        }
        server.start()
        try {
            val base = "http://127.0.0.1:${server.address.port}"
            val api = BookingApi(base, tokenProvider = { "secret-token" })
            assertEquals(user, api.me())
            assertEquals("Bearer secret-token", seenAuth)
            assertEquals("/api/me", seenPath)
            assertEquals("GET", seenMethod)

            val updated = api.updateBookingStatus("b1", BookingStatus.CONFIRMED)
            assertEquals(booking, updated)
            assertEquals("PATCH", seenMethod)
            assertEquals("/api/bookings/b1/status", seenPath)
        } finally {
            server.stop(0)
        }
    }

    @Test
    fun apiClientMapsApiErrorAndSupportsLogout204() {
        val server = HttpServer.create(InetSocketAddress("127.0.0.1", 0), 0)
        server.createContext("/api/auth/login") { exchange ->
            val bytes = """{"error":"Email exists","code":"CONFLICT"}""".toByteArray()
            exchange.responseHeaders.add("Content-Type", "application/json")
            exchange.sendResponseHeaders(409, bytes.size.toLong())
            exchange.responseBody.use { it.write(bytes) }
        }
        server.createContext("/api/auth/logout") { exchange ->
            exchange.sendResponseHeaders(204, -1)
            exchange.close()
        }
        server.start()
        try {
            val base = "http://127.0.0.1:${server.address.port}"
            val api = BookingApi(base, tokenProvider = { "token" })
            val error = assertFailsWith<ApiException> {
                api.login("a@b.test", "password123")
            }
            assertEquals(409, error.status)
            assertEquals("CONFLICT", error.code)
            assertEquals("Email exists", error.message)
            api.logout()
        } finally {
            server.stop(0)
        }
    }

    @Test
    fun inMemoryTokenStore() {
        val store = InMemoryTokenStore()
        assertNull(store.load())
        store.save("token-1")
        assertEquals("token-1", store.load())
        store.delete()
        assertNull(store.load())
    }
}

object JsonFixtures {
    val userEnvelope = """
        {"user":{"id":"u1","name":"Staff","email":"staff@example.test","role":"staff"}}
    """.trimIndent()

    val bookingEnvelope = """
        {"booking":{"id":"b1","customerId":"c1","serviceId":"s1","staffId":"st1","startsAt":"2026-12-01T10:00:00Z","endsAt":"2026-12-01T10:30:00Z","status":"pending","notes":"","createdAt":"2026-11-30T10:00:00Z","updatedAt":"2026-11-30T10:00:00Z"}}
    """.trimIndent()
}
