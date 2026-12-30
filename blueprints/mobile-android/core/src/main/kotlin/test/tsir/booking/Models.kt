package test.tsir.booking

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
enum class Role {
    @SerialName("customer")
    CUSTOMER,

    @SerialName("staff")
    STAFF,
}

@Serializable
data class User(
    val id: String,
    val name: String,
    val email: String,
    val role: Role,
)

@Serializable
data class Service(
    val id: String,
    val name: String,
    val durationMinutes: Int,
    val priceCents: Int,
    val active: Boolean,
)

@Serializable
data class Staff(
    val id: String,
    val name: String,
    val serviceIds: List<String> = emptyList(),
)

@Serializable
enum class BookingStatus {
    @SerialName("pending")
    PENDING,

    @SerialName("confirmed")
    CONFIRMED,

    @SerialName("declined")
    DECLINED,

    @SerialName("cancelled")
    CANCELLED,
}

@Serializable
data class Booking(
    val id: String,
    val customerId: String,
    val serviceId: String,
    val staffId: String,
    val startsAt: String,
    val endsAt: String,
    val status: BookingStatus,
    val notes: String,
    val createdAt: String,
    val updatedAt: String,
)

@Serializable
data class AuthResponse(val user: User, val token: String)

@Serializable
data class UserEnvelope(val user: User)

@Serializable
data class ServicesEnvelope(val services: List<Service>)

@Serializable
data class ServiceEnvelope(val service: Service)

@Serializable
data class StaffEnvelope(val staff: List<Staff>)

@Serializable
data class StaffMemberEnvelope(val staff: Staff)

@Serializable
data class BookingsEnvelope(val bookings: List<Booking>)

@Serializable
data class BookingEnvelope(val booking: Booking)

@Serializable
data class AvailabilityResponse(
    val date: String,
    val serviceId: String,
    val staffId: String,
    val slots: List<String>,
)

@Serializable
data class APIErrorBody(val error: String, val code: String)

@Serializable
data class RegisterRequest(val name: String, val email: String, val password: String)

@Serializable
data class LoginRequest(val email: String, val password: String)

@Serializable
data class ServiceInput(val name: String, val durationMinutes: Int, val priceCents: Int = 0)

@Serializable
data class ServicePatch(
    val name: String? = null,
    val durationMinutes: Int? = null,
    val priceCents: Int? = null,
    val active: Boolean? = null,
)

@Serializable
data class StaffServicesRequest(val serviceIds: List<String>)

@Serializable
data class BookingInput(
    val serviceId: String,
    val staffId: String,
    val startsAt: String,
    val notes: String = "",
)

@Serializable
data class StatusRequest(val status: BookingStatus)

class ApiException(
    val status: Int,
    val code: String,
    message: String,
) : Exception(message)
