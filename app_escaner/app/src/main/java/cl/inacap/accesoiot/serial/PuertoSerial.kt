package cl.inacap.accesoiot.serial

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.hardware.usb.UsbManager
import android.os.Build
import androidx.core.content.ContextCompat
import com.hoho.android.usbserial.driver.CdcAcmSerialDriver
import com.hoho.android.usbserial.driver.UsbSerialPort
import com.hoho.android.usbserial.driver.UsbSerialProber
import com.hoho.android.usbserial.util.SerialInputOutputManager
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.withContext

/** Enlace USB OTG con el ESP32-C3 (CDC): 115200 8N1, comandos de un carácter y líneas de texto de vuelta. */
class PuertoSerial(contexto: Context) {
    private val app = contexto.applicationContext
    private val usb = app.getSystemService(Context.USB_SERVICE) as UsbManager
    private var puerto: UsbSerialPort? = null
    private var io: SerialInputOutputManager? = null
    private val buffer = StringBuilder()

    private val _lineas = MutableSharedFlow<String>(extraBufferCapacity = 64)
    val lineas: Flow<String> = _lineas.asSharedFlow()

    private val _conectado = MutableStateFlow(false)
    val conectado: StateFlow<Boolean> = _conectado

    private val _mensaje = MutableStateFlow<String?>(null)
    val mensaje: StateFlow<String?> = _mensaje

    private val prober = UsbSerialProber(
        UsbSerialProber.getDefaultProbeTable().apply { addProduct(VID_ESPRESSIF, PID_CDC, CdcAcmSerialDriver::class.java) },
    )

    private val receptorPermiso = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) {
            if (i.action == ACCION_PERMISO) conectar()
        }
    }

    init {
        ContextCompat.registerReceiver(app, receptorPermiso, IntentFilter(ACCION_PERMISO), ContextCompat.RECEIVER_NOT_EXPORTED)
    }

    /** Busca el ESP32, pide permiso USB si hace falta y abre el puerto. */
    fun conectar() {
        if (_conectado.value) return
        val driver = prober.findAllDrivers(usb).firstOrNull()
        if (driver == null) { _mensaje.value = "No se detectó el ESP32 (revisa el cable OTG)"; return }
        val dispositivo = driver.device
        if (!usb.hasPermission(dispositivo)) {
            val flags = if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_IMMUTABLE else 0
            val pi = PendingIntent.getBroadcast(app, 0, Intent(ACCION_PERMISO).setPackage(app.packageName), flags)
            usb.requestPermission(dispositivo, pi)
            _mensaje.value = "Acepta el permiso USB para continuar"
            return
        }
        val conexion = usb.openDevice(dispositivo)
        if (conexion == null) { _mensaje.value = "No se pudo abrir el dispositivo USB"; return }
        try {
            val p = driver.ports[0]
            p.open(conexion)
            p.setParameters(115200, 8, UsbSerialPort.STOPBITS_1, UsbSerialPort.PARITY_NONE)
            p.setDTR(true)
            puerto = p
            io = SerialInputOutputManager(p, object : SerialInputOutputManager.Listener {
                override fun onNewData(data: ByteArray) = recibir(data)
                override fun onRunError(e: Exception) { cerrar("Se perdió la conexión serial") }
            }).also { it.start() }
            _conectado.value = true
            _mensaje.value = "Conectado al ESP32 por USB"
        } catch (e: Exception) {
            cerrar("No se pudo abrir el puerto: ${e.message}")
        }
    }

    private fun recibir(datos: ByteArray) {
        synchronized(buffer) {
            buffer.append(String(datos, Charsets.UTF_8))
            while (true) {
                val fin = buffer.indexOf("\n")
                if (fin < 0) break
                val linea = buffer.substring(0, fin).trim()
                buffer.delete(0, fin + 1)
                if (linea.isNotEmpty()) _lineas.tryEmit(linea)
            }
            if (buffer.length > 4096) buffer.clear()
        }
    }

    /** Envía una orden de un carácter: A abrir, D denegar, C cerrar, E estado. */
    suspend fun enviar(comando: Char): Boolean = withContext(Dispatchers.IO) {
        val p = puerto ?: return@withContext false
        try {
            p.write(byteArrayOf(comando.code.toByte()), 1000)
            true
        } catch (e: Exception) {
            cerrar("Falló el envío: ${e.message}")
            false
        }
    }

    fun desconectar() = cerrar("Desconectado")

    private fun cerrar(aviso: String?) {
        io?.stop(); io = null
        runCatching { puerto?.close() }; puerto = null
        _conectado.value = false
        if (aviso != null) _mensaje.value = aviso
    }

    fun liberar() {
        cerrar(null)
        runCatching { app.unregisterReceiver(receptorPermiso) }
    }

    private companion object {
        const val ACCION_PERMISO = "cl.inacap.accesoiot.USB_PERMISO"
        const val VID_ESPRESSIF = 0x303A
        const val PID_CDC = 0x1001
    }
}
