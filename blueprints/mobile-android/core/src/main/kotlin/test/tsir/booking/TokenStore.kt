package test.tsir.booking

/** Token persistence boundary. The Android app uses Keystore-backed DataStore. */
interface TokenStore {
    fun load(): String?
    fun save(token: String)
    fun delete()
}

class InMemoryTokenStore(initial: String? = null) : TokenStore {
    private var token: String? = initial

    override fun load(): String? = token

    override fun save(token: String) {
        this.token = token
    }

    override fun delete() {
        token = null
    }
}
