package test.tsir.booking.android

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.launch
import test.tsir.booking.ApiException
import test.tsir.booking.BookingApi
import test.tsir.booking.Booking
import test.tsir.booking.BookingStatus
import test.tsir.booking.Service

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val store = DataStoreTokenStore(applicationContext)
        val baseUrl = "https://booking.example.test"
        var token: String? = null
        val scopeToken = { token }
        val api = BookingApi(baseUrl, tokenProvider = scopeToken)
        setContent {
            MaterialTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    BookingScreen(
                        api = api,
                        onLogin = { email, password ->
                            val response = api.login(email, password)
                            token = response.token
                            store.save(response.token)
                            response.user.name
                        },
                        onRegister = { name, email, password ->
                            val response = api.register(name, email, password)
                            token = response.token
                            store.save(response.token)
                            response.user.name
                        },
                        onLogout = {
                            runCatching { api.logout() }
                            token = null
                            store.delete()
                        },
                        restoreToken = { store.load() },
                    )
                }
            }
        }
    }
}

@Composable
private fun BookingScreen(
    api: BookingApi,
    onLogin: suspend (String, String) -> String,
    onRegister: suspend (String, String, String) -> String,
    onLogout: suspend () -> Unit,
    restoreToken: suspend () -> String?,
) {
    val scope = rememberCoroutineScope()
    var email by remember { mutableStateOf("staff@example.test") }
    var password by remember { mutableStateOf("password123") }
    var name by remember { mutableStateOf("") }
    var message by remember { mutableStateOf("Sign in to load services and bookings.") }
    var services by remember { mutableStateOf<List<Service>>(emptyList()) }
    var bookings by remember { mutableStateOf<List<Booking>>(emptyList()) }
    var signedIn by remember { mutableStateOf(false) }

    fun runAction(block: suspend () -> String) {
        scope.launch {
            try {
                message = block()
            } catch (error: ApiException) {
                message = "${error.status} ${error.code}: ${error.message}"
            } catch (error: Exception) {
                message = error.message ?: "Request failed"
            }
        }
    }

    Column(
        modifier = Modifier
            .padding(16.dp)
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text("TSIR Booking", style = MaterialTheme.typography.headlineSmall)
        OutlinedTextField(value = email, onValueChange = { email = it }, label = { Text("Email") })
        OutlinedTextField(value = password, onValueChange = { password = it }, label = { Text("Password") })
        OutlinedTextField(value = name, onValueChange = { name = it }, label = { Text("Name (registration)") })
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = {
                runAction {
                    val user = onLogin(email, password)
                    signedIn = true
                    services = api.services()
                    bookings = api.bookings()
                    "Signed in as $user"
                }
            }) { Text("Log in") }
            Button(onClick = {
                runAction {
                    val user = onRegister(name, email, password)
                    signedIn = true
                    services = api.services()
                    bookings = api.bookings()
                    "Welcome $user"
                }
            }) { Text("Register") }
            Button(onClick = {
                runAction {
                    onLogout()
                    signedIn = false
                    services = emptyList()
                    bookings = emptyList()
                    "Signed out"
                }
            }) { Text("Sign out") }
        }
        Button(onClick = {
            runAction {
                val restored = restoreToken()
                if (restored != null) {
                    signedIn = true
                    services = api.services()
                    bookings = api.bookings()
                    "Restored session: ${services.size} services, ${bookings.size} bookings"
                } else {
                    "No saved session"
                }
            }
        }) { Text("Restore session") }
        Text(message)
        if (signedIn) {
            Text("Services", style = MaterialTheme.typography.titleMedium)
            services.forEach { service ->
                Text("${service.name} - ${service.durationMinutes} minutes, ${service.priceCents} cents")
            }
            Text("Bookings", style = MaterialTheme.typography.titleMedium)
            bookings.forEach { booking ->
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("${booking.startsAt} - ${booking.status.name.lowercase()}")
                    if (booking.status == BookingStatus.PENDING || booking.status == BookingStatus.CONFIRMED) {
                        Button(onClick = {
                            runAction {
                                api.updateBookingStatus(booking.id, BookingStatus.CANCELLED)
                                bookings = api.bookings()
                                "Booking cancelled"
                            }
                        }) { Text("Cancel") }
                    }
                }
            }
        }
    }
}
