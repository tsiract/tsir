package test.tsir.booking.android

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.first

private val Context.sessionDataStore by preferencesDataStore(name = "tsir_session")

/**
 * Stores an encrypted session token in app-private DataStore.
 * The value is encrypted with a Keystore-held AES-GCM key before it reaches disk.
 */
class DataStoreTokenStore(
    private val context: Context,
    private val cipher: KeystoreCipher = KeystoreCipher(),
) {
    private val key = stringPreferencesKey("encrypted_session_token")

    suspend fun load(): String? {
        val encrypted = context.sessionDataStore.data.first()[key] ?: return null
        val token = cipher.decrypt(encrypted)
        if (token == null) {
            delete()
            return null
        }
        return token
    }

    suspend fun save(token: String) {
        val encrypted = cipher.encrypt(token)
        context.sessionDataStore.edit { preferences ->
            preferences[key] = encrypted
        }
    }

    suspend fun delete() {
        context.sessionDataStore.edit { preferences ->
            preferences.remove(key)
        }
    }
}
