package cl.inacap.accesoiot.data

import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone
import java.util.UUID
import kotlin.math.sqrt

// Lógica pura (sin Android) para poder probarla en la JVM.

const val MAX_REINTENTOS = 3
const val MAX_COLA = 500
const val MAX_LOTE = 200
const val MAX_DETALLE = 120
const val UMBRAL_CONSISTENCIA_ENROLAMIENTO = 0.50f

data class Evento(
    val uuid: String,
    val tipo: String,
    val metodo: String,
    val detalle: String,
    val fecha: String,
    val intentos: Int = 0,
)

/** Espera antes del reintento N (1..3): 500 ms, 1 s, 2 s. */
fun esperaBackoff(reintento: Int): Long = 500L shl (reintento - 1).coerceIn(0, 10)

/** Solo se reintenta ante fallas de red; si el servidor respondió (cualquier código HTTP) no se insiste. */
fun debeReintentar(error: Throwable?, codigoHttp: Int? = null): Boolean =
    codigoHttp == null && error is IOException

/** Cuántas filas hay que borrar (las más antiguas) para que la cola no pase de [max]. */
fun filasASobrar(total: Int, max: Int = MAX_COLA): Int = (total - max).coerceAtLeast(0)

fun fechaIso(ms: Long): String =
    SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ssXXX", Locale.US).format(Date(ms))

/** Lee una fecha ISO-8601 del servidor (con o sin zona; sin zona se asume UTC). Null si no se entiende. */
fun parsearIso(texto: String): Long? {
    var t = texto.trim().replace(Regex("\\.\\d+"), "")
    if (!Regex(".*(Z|[+-]\\d{2}:?\\d{2})$").matches(t)) t += "Z"
    return try {
        SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ssXXX", Locale.US).parse(t)?.time
    } catch (e: Exception) {
        null
    }
}

fun formatearFecha(ms: Long): String =
    SimpleDateFormat("dd-MM-yyyy HH:mm:ss", Locale.US).apply { timeZone = TimeZone.getDefault() }.format(Date(ms))

fun nuevoEvento(tipo: String, metodo: String, detalle: String, ahoraMs: Long = System.currentTimeMillis()) =
    Evento(UUID.randomUUID().toString(), tipo, metodo, detalle.take(MAX_DETALLE), fechaIso(ahoraMs))

fun construirLote(eventos: List<Evento>): JSONObject {
    val arr = JSONArray()
    eventos.take(MAX_LOTE).forEach { e ->
        arr.put(
            JSONObject()
                .put("uuid", e.uuid)
                .put("tipo", e.tipo)
                .put("metodo", e.metodo)
                .put("detalle", e.detalle.take(MAX_DETALLE))
                .put("fecha", e.fecha),
        )
    }
    return JSONObject().put("eventos", arr)
}

/** Detalle del evento sin conexión: nunca incluye el código TOTP del QR ni datos biométricos. */
fun detalleOffline(metodo: String, contenidoQr: String? = null): String {
    if (metodo != "qr") return "rostro"
    val partes = contenidoQr?.split(":")
    val id = partes?.getOrNull(1)?.takeIf { partes.size >= 3 && it.length in 1..9 && it.all(Char::isDigit) }
    return if (id != null) "QR de usuario $id" else "QR"
}

/** Mensaje de error si las credenciales no cumplen los largos del servidor; null si están bien. */
fun validarCredenciales(usuario: String, contrasena: String): String? = when {
    usuario.trim().length !in 3..40 -> "El usuario debe tener entre 3 y 40 caracteres"
    contrasena.length !in 8..128 -> "La contraseña debe tener entre 8 y 128 caracteres"
    else -> null
}

/** Similitud coseno entre dos vectores; devuelve 0 si alguno es nulo o difieren en largo. */
fun similitudCoseno(a: FloatArray, b: FloatArray): Float {
    if (a.size != b.size || a.isEmpty()) return 0f
    var punto = 0.0
    var normaA = 0.0
    var normaB = 0.0
    for (i in a.indices) {
        val x = a[i].toDouble()
        val y = b[i].toDouble()
        punto += x * y
        normaA += x * x
        normaB += y * y
    }
    if (normaA == 0.0 || normaB == 0.0) return 0f
    return (punto / (sqrt(normaA) * sqrt(normaB))).toFloat()
}

/** Evita mezclar rostros de personas distintas dentro del mismo enrolamiento. */
fun muestraConsistente(
    muestras: List<FloatArray>,
    nueva: FloatArray,
    umbral: Float = UMBRAL_CONSISTENCIA_ENROLAMIENTO,
): Boolean = muestras.all { similitudCoseno(it, nueva) >= umbral }
