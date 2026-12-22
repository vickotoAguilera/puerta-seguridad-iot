package cl.inacap.accesoiot.data

import cl.inacap.accesoiot.BuildConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL

const val MENSAJE_SIN_CONEXION = "Sin conexión: acceso denegado, el intento quedó registrado"

data class Resultado(
    val permitido: Boolean,
    val nombre: String?,
    val motivo: String,
    val sinConexion: Boolean = false,
    val sesionVencida: Boolean = false,
)
data class UsuarioNuevo(val id: Int, val secreto: String)
data class PersonaRegistrada(val id: Int, val nombre: String, val activo: Boolean, val rostros: Int)
data class AccesoServidor(
    val id: Int,
    val usuarioId: Int?,
    val nombre: String?,
    val permitido: Boolean,
    val motivo: String,
    val fecha: String,
)

/** [codigo] es el HTTP recibido (0 si no hubo respuesta); 401 significa sesión vencida. */
class ApiException(mensaje: String, val codigo: Int = 0) : Exception(mensaje)

private class Respuesta(val codigo: Int, val cuerpo: String)

object ApiClient {
    @Volatile
    var baseUrl: String = BuildConfig.SERVER_URL

    private fun una(metodo: String, ruta: String, cuerpo: JSONObject?, token: String?): Respuesta {
        val con = (URL("${baseUrl.trimEnd('/')}$ruta").openConnection() as HttpURLConnection).apply {
            requestMethod = metodo
            connectTimeout = 4000
            readTimeout = 8000
            setRequestProperty("Accept", "application/json")
            if (token != null) setRequestProperty("Authorization", "Bearer $token")
            if (cuerpo != null) {
                doOutput = true
                setRequestProperty("Content-Type", "application/json")
            }
        }
        try {
            if (cuerpo != null) con.outputStream.use { it.write(cuerpo.toString().toByteArray()) }
            val codigo = con.responseCode
            val stream = if (codigo in 200..299) con.inputStream else con.errorStream
            return Respuesta(codigo, stream?.bufferedReader()?.readText() ?: "")
        } finally {
            con.disconnect()
        }
    }

    /** Reintenta con backoff exponencial solo ante IOException/timeout; las respuestas HTTP (incluidas 4xx) no se reintentan. */
    private suspend fun solicitar(
        metodo: String, ruta: String, cuerpo: JSONObject?, token: String?, maxReintentos: Int = MAX_REINTENTOS,
    ): Respuesta {
        var reintento = 0
        while (true) {
            try {
                return withContext(Dispatchers.IO) { una(metodo, ruta, cuerpo, token) }
            } catch (e: IOException) {
                reintento++
                if (!debeReintentar(e) || reintento > maxReintentos) throw e
                delay(esperaBackoff(reintento))
            }
        }
    }

    private suspend fun solicitarOError(metodo: String, ruta: String, cuerpo: JSONObject?, token: String?): Respuesta =
        try {
            solicitar(metodo, ruta, cuerpo, token)
        } catch (e: IOException) {
            throw ApiException("Sin conexión con el servidor")
        }

    private fun aResultado(r: Respuesta): Resultado = when {
        r.codigo == 401 -> Resultado(false, null, "Sesión vencida", sesionVencida = true)
        r.codigo >= 500 -> Resultado(false, null, MENSAJE_SIN_CONEXION, sinConexion = true)
        r.codigo != 200 -> Resultado(false, null, "Servidor respondió ${r.codigo}")
        else -> JSONObject(r.cuerpo).let {
            Resultado(
                permitido = it.getBoolean("permitido"),
                nombre = it.optString("nombre").takeIf { n -> n.isNotBlank() && n != "null" },
                motivo = it.getString("motivo"),
            )
        }
    }

    // Un solo reintento: la persona espera frente a la puerta, y si la primera petición sí llegó,
    // reenviar el mismo QR solo daría "Código ya utilizado".
    private suspend fun validarEn(ruta: String, cuerpo: JSONObject, token: String): Resultado =
        try {
            aResultado(solicitar("POST", ruta, cuerpo, token, maxReintentos = 1))
        } catch (e: IOException) {
            Resultado(false, null, MENSAJE_SIN_CONEXION, sinConexion = true)
        } catch (e: Exception) {
            Resultado(false, null, "Respuesta inválida del servidor")
        }

    /** Envía el contenido del QR al servidor y devuelve la decisión. */
    suspend fun validar(qr: String, token: String): Resultado =
        validarEn("/api/validar", JSONObject().put("qr", qr), token)

    /** Envía solo el vector del rostro (nunca la imagen). */
    suspend fun validarRostro(vector: FloatArray, token: String): Resultado =
        validarEn("/api/validar-rostro", JSONObject().put("vector", aJson(vector)), token)

    suspend fun login(usuario: String, contrasena: String): Sesion {
        val r = solicitarOError("POST", "/api/auth/login", JSONObject().put("usuario", usuario).put("contrasena", contrasena), null)
        return when (r.codigo) {
            200 -> JSONObject(r.cuerpo).let { Sesion(it.getString("token"), it.optString("nombre", usuario), it.getString("rol"), it.getString("expira")) }
            401 -> throw ApiException("Usuario o contraseña incorrectos", 401)
            429 -> throw ApiException("Demasiados intentos fallidos. Espera unos minutos y reintenta", 429)
            422 -> throw ApiException("Usuario o contraseña con formato inválido", 422)
            else -> throw ApiException("El servidor respondió ${r.codigo}", r.codigo)
        }
    }

    /** Mejor esfuerzo: la sesión local ya se borró, esto solo invalida el token en el servidor. */
    suspend fun logout(token: String) {
        try { solicitar("POST", "/api/auth/logout", null, token) } catch (_: Exception) {}
    }

    private fun leerDetalle(r: Respuesta): String? =
        runCatching { JSONObject(r.cuerpo).optString("detail").takeIf { it.isNotBlank() && it != "null" } }.getOrNull()

    private fun comprobar(r: Respuesta, mensaje: String) {
        when (r.codigo) {
            in 200..299 -> Unit
            401 -> throw ApiException("Sesión vencida", 401)
            403 -> throw ApiException("Requiere rol de administrador", 403)
            422 -> throw ApiException(leerDetalle(r) ?: "$mensaje (422)", 422)
            else -> throw ApiException(leerDetalle(r) ?: "$mensaje (${r.codigo})", r.codigo)
        }
    }

    suspend fun crearUsuario(token: String, nombre: String): UsuarioNuevo {
        val r = solicitarOError("POST", "/api/usuarios", JSONObject().put("nombre", nombre), token)
        comprobar(r, "No se pudo crear el usuario")
        return JSONObject(r.cuerpo).let { UsuarioNuevo(it.getInt("id"), it.getString("secreto")) }
    }

    /** Crea la persona y sus vectores faciales en una sola transacción (sin usuarios huérfanos). */
    suspend fun crearUsuarioConRostro(token: String, nombre: String, vectores: List<FloatArray>): UsuarioNuevo {
        val cuerpo = JSONObject()
            .put("nombre", nombre)
            .put("consentimiento", true)
            .put("vectores", JSONArray().also { arr -> vectores.forEach { arr.put(aJson(it)) } })
        val r = solicitarOError("POST", "/api/usuarios/con-rostro", cuerpo, token)
        comprobar(r, "No se pudo guardar el rostro")
        return JSONObject(r.cuerpo).let { UsuarioNuevo(it.getInt("id"), it.getString("secreto")) }
    }

    suspend fun enrolar(token: String, usuarioId: Int, vectores: List<FloatArray>) {
        val cuerpo = JSONObject()
            .put("usuario_id", usuarioId)
            .put("consentimiento", true)
            .put("vectores", JSONArray().also { arr -> vectores.forEach { arr.put(aJson(it)) } })
        comprobar(solicitarOError("POST", "/api/rostros/enrolar", cuerpo, token), "No se pudo guardar el rostro")
    }

    suspend fun usuarios(token: String): List<PersonaRegistrada> {
        val r = solicitarOError("GET", "/api/usuarios", null, token)
        comprobar(r, "No se pudo leer la lista de personas")
        val arr = JSONArray(r.cuerpo)
        return (0 until arr.length()).map {
            val o = arr.getJSONObject(it)
            PersonaRegistrada(o.getInt("id"), o.getString("nombre"), o.optBoolean("activo", true), o.optInt("rostros", 0))
        }
    }

    suspend fun borrarRostro(token: String, usuarioId: Int): Int {
        val r = solicitarOError("DELETE", "/api/rostros/$usuarioId", null, token)
        comprobar(r, "No se pudieron eliminar los datos faciales")
        return JSONObject(r.cuerpo).optInt("eliminados", 0)
    }

    suspend fun borrarUsuario(token: String, usuarioId: Int) {
        val r = solicitarOError("DELETE", "/api/usuarios/$usuarioId", null, token)
        comprobar(r, "No se pudo eliminar la persona")
    }

    suspend fun accesos(token: String, limite: Int = 50): List<AccesoServidor> {
        val r = solicitarOError("GET", "/api/accesos?limite=$limite", null, token)
        comprobar(r, "No se pudo leer el historial")
        val arr = JSONArray(r.cuerpo)
        return (0 until arr.length()).map {
            val o = arr.getJSONObject(it)
            AccesoServidor(
                o.optInt("id"),
                if (o.isNull("usuario_id")) null else o.optInt("usuario_id"),
                o.optString("nombre").takeIf { n -> n.isNotBlank() && n != "null" },
                o.optBoolean("permitido"),
                o.optString("motivo"),
                o.optString("fecha"),
            )
        }
    }

    /** [accion]: abrir, denegar o estado. Devuelve "abierta", "denegado" o "cerrada". */
    suspend fun puerta(token: String, accion: String): String {
        val r = solicitarOError("GET", "/api/puerta/$accion", null, token)
        if (r.codigo == 503) throw ApiException("La puerta no responde", 503)
        comprobar(r, "Falló la orden a la puerta")
        return JSONObject(r.cuerpo).optString("estado", "desconocido")
    }

    /** Envía un lote de eventos pendientes. Devuelve el código HTTP; lanza IOException si no hay red. */
    suspend fun enviarLote(token: String, eventos: List<Evento>): Int =
        solicitar("POST", "/api/eventos/lote", construirLote(eventos), token).codigo

    private fun aJson(v: FloatArray) = JSONArray().also { a -> v.forEach { a.put(it.toDouble()) } }
}
