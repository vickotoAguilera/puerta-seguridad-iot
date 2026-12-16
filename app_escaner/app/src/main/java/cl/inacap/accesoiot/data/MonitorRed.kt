package cl.inacap.accesoiot.data

import android.content.Context
import android.net.ConnectivityManager
import android.net.Network
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

/** Estado de la red del sistema como StateFlow (true = hay red). */
class MonitorRed(contexto: Context) {
    private val cm = contexto.applicationContext.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
    private val _enLinea = MutableStateFlow(cm.activeNetwork != null)
    val enLinea: StateFlow<Boolean> = _enLinea

    private val callback = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) { _enLinea.value = true }
        override fun onLost(network: Network) { _enLinea.value = false }
    }

    init { cm.registerDefaultNetworkCallback(callback) }

    fun detener() { runCatching { cm.unregisterNetworkCallback(callback) } }
}
