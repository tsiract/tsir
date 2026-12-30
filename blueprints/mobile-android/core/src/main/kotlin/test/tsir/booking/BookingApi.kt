package test.tsir.booking

import java.net.URI
import java.net.URLEncoder
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse
import java.nio.charset.StandardCharsets
import java.time.Duration
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json

/**
 * Typed client for the shared booking API contract.
 * Uses only the JDK HttpClient so the core module runs on the JVM without Android.
 */
class BookingApi(
    baseUrl: String,
    private val tokenProvider: () -> String? = { null },
    private val httpClient: HttpClient = HttpClient.newBuilder()
        .connectTimeout(Duration.ofSeconds(15))
        .build(),
) {
    private val base = baseUrl.trimEnd('/')
    private val json = Json {
        ignoreUnknownKeys = true
        explicitNulls = false
        encodeDefaults = true
    }

    fun health(): Boolean {
        val body = request("GET", "/api/health", authenticated = false)
        return json.decodeFromString<Map<String, String>>(body)["status"] == "ok"
    }

    fun register(name: String, email: String, password: String): AuthResponse =
        request(
            "POST",
            "/api/auth/register",
            body = json.encodeToString(RegisterRequest(name, email, password)),
            authenticated = false,
        ).let { json.decodeFromString<AuthResponse>(it) }

    fun login(email: String, password: String): AuthResponse =
        request(
            "POST",
            "/api/auth/login",
            body = json.encodeToString(LoginRequest(email, password)),
            authenticated = false,
        ).let { json.decodeFromString<AuthResponse>(it) }

    fun logout() {
        request("POST", "/api/auth/logout", expectNoContent = true)
    }

    fun me(): User = json.decodeFromString<UserEnvelope>(request("GET", "/api/me")).user

    fun services(includeInactive: Boolean = false): List<Service> {
        val query = if (includeInactive) mapOf("all" to "1") else emptyMap()
        return json.decodeFromString<ServicesEnvelope>(request("GET", "/api/services", query = query)).services
    }

    fun createService(name: String, durationMinutes: Int, priceCents: Int = 0): Service =
        json.decodeFromString<ServiceEnvelope>(
            request(
                "POST",
                "/api/services",
                body = json.encodeToString(ServiceInput(name, durationMinutes, priceCents)),
            ),
        ).service

    fun updateService(
        id: String,
        name: String? = null,
        durationMinutes: Int? = null,
        priceCents: Int? = null,
        active: Boolean? = null,
    ): Service =
        json.decodeFromString<ServiceEnvelope>(
            request(
                "PATCH",
                "/api/services/${encodePath(id)}",
                body = json.encodeToString(ServicePatch(name, durationMinutes, priceCents, active)),
            ),
        ).service

    fun staffList(): List<Staff> =
        json.decodeFromString<StaffEnvelope>(request("GET", "/api/staff", authenticated = false)).staff

    fun staffMe(): Staff =
        json.decodeFromString<StaffMemberEnvelope>(request("GET", "/api/staff/me")).staff

    fun setStaffServices(serviceIds: List<String>): Staff =
        json.decodeFromString<StaffMemberEnvelope>(
            request(
                "PUT",
                "/api/staff/me/services",
                body = json.encodeToString(StaffServicesRequest(serviceIds)),
            ),
        ).staff

    fun availability(serviceId: String, staffId: String, date: String): AvailabilityResponse =
        json.decodeFromString<AvailabilityResponse>(
            request(
                "GET",
                "/api/availability",
                query = mapOf("serviceId" to serviceId, "staffId" to staffId, "date" to date),
                authenticated = false,
            ),
        )

    fun createBooking(serviceId: String, staffId: String, startsAt: String, notes: String = ""): Booking =
        json.decodeFromString<BookingEnvelope>(
            request(
                "POST",
                "/api/bookings",
                body = json.encodeToString(BookingInput(serviceId, staffId, startsAt, notes)),
            ),
        ).booking

    fun bookings(): List<Booking> =
        json.decodeFromString<BookingsEnvelope>(request("GET", "/api/bookings")).bookings

    fun booking(id: String): Booking =
        json.decodeFromString<BookingEnvelope>(request("GET", "/api/bookings/${encodePath(id)}")).booking

    fun updateBookingStatus(id: String, status: BookingStatus): Booking =
        json.decodeFromString<BookingEnvelope>(
            request(
                "PATCH",
                "/api/bookings/${encodePath(id)}/status",
                body = json.encodeToString(StatusRequest(status)),
            ),
        ).booking

    private fun encodePath(value: String): String =
        URLEncoder.encode(value, StandardCharsets.UTF_8).replace("+", "%20")

    private fun encodeQuery(query: Map<String, String>): String =
        query.entries.joinToString("&") { (key, value) ->
            "${encodePath(key)}=${encodePath(value)}"
        }

    private fun request(
        method: String,
        path: String,
        query: Map<String, String> = emptyMap(),
        body: String? = null,
        authenticated: Boolean = true,
        expectNoContent: Boolean = false,
    ): String {
        val url = if (query.isEmpty()) "$base$path" else "$base$path?${encodeQuery(query)}"
        val builder = HttpRequest.newBuilder()
            .uri(URI.create(url))
            .timeout(Duration.ofSeconds(30))
            .header("Accept", "application/json")
        if (body != null) {
            builder.header("Content-Type", "application/json")
        }
        if (authenticated) {
            tokenProvider()?.let { builder.header("Authorization", "Bearer $it") }
        }
        val publisher = if (body == null) {
            HttpRequest.BodyPublishers.noBody()
        } else {
            HttpRequest.BodyPublishers.ofString(body, StandardCharsets.UTF_8)
        }
        val response = try {
            httpClient.send(builder.method(method, publisher).build(), HttpResponse.BodyHandlers.ofString())
        } catch (error: Exception) {
            throw IllegalStateException("Transport error: ${error.message}", error)
        }
        val status = response.statusCode()
        if (status !in 200..299) {
            val parsed = runCatching { json.decodeFromString<APIErrorBody>(response.body()) }.getOrNull()
            throw ApiException(
                status = status,
                code = parsed?.code ?: "HTTP_$status",
                message = parsed?.error ?: "Request failed",
            )
        }
        if (expectNoContent) return ""
        return response.body()
    }
}
