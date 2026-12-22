package cl.inacap.accesoiot

import android.app.Application
import android.os.SystemClock
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import cl.inacap.accesoiot.data.AccesoServidor
import cl.inacap.accesoiot.data.AlmacenSeguro
import cl.inacap.accesoiot.data.ApiClient
import cl.inacap.accesoiot.data.ApiException
import cl.inacap.accesoiot.data.BaseLocal
import cl.inacap.accesoiot.data.MonitorRed
import cl.inacap.accesoiot.data.PersonaRegistrada
import cl.inacap.accesoiot.data.Registro
import cl.inacap.accesoiot.data.Resultado
import cl.inacap.accesoiot.data.Sesion
import cl.inacap.accesoiot.data.Sincronizacion
import cl.inacap.accesoiot.data.detalleOffline
import cl.inacap.accesoiot.data.formatearFecha
import cl.inacap.accesoiot.data.muestraConsistente
import cl.inacap.accesoiot.data.nuevoEvento
import cl.inacap.accesoiot.data.parsearIso
import cl.inacap.accesoiot.data.validarCredenciales
import cl.inacap.accesoiot.serial.PuertoSerial
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.drop
import kotlinx.coroutines.flow.filter
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

sealed interface Estado {
    data object Listo : Estado
    data object Validando : Estado
    data class Respuesta(val r: Resultado) : Estado
}

sealed interface Enrolamiento {
    data object Cerrado : Enrolamiento
    data object Formulario : Enrolamiento
    data object Preparando : Enrolamiento
    data class Capturando(val n: Int, val total: Int, val aviso: String? = null) : Enrolamiento
    data class Terminado(val id: Int, val nombre: String, val secreto: String) : Enrolamiento
    data class Falla(val mensaje: String) : Enrolamiento
}

enum class Pantalla { Login, Escaner, Historial, Puerta, Personas }

/** Fila del historial, ya lista para mostrar (local o del servidor). */
data class ItemHistorial(val fecha: String, val titulo: String, val detalle: String, val permitido: Boolean, val pendiente: Boolean)

class ScanViewModel(app: Application) : AndroidViewModel(app) {
    private val almacen = AlmacenSeguro(app)
    private val db = BaseLocal.obtener(app)
    private val red = MonitorRed(app)
    val serial = PuertoSerial(app)

    private val _sesion = MutableStateFlow(almacen.leer())
    val sesion: StateFlow<Sesion?> = _sesion

    private val _pantalla = MutableStateFlow(if (_sesion.value != null) Pantalla.Escaner else Pantalla.Login)
    val pantalla: StateFlow<Pantalla> = _pantalla

    val enLinea: StateFlow<Boolean> = red.enLinea
    val pendientes: StateFlow<Int> = db.pendientes

    private val _estado = MutableStateFlow<Estado>(Estado.Listo)
    val estado: StateFlow<Estado> = _estado

    private val _enrol = MutableStateFlow<Enrolamiento>(Enrolamiento.Cerrado)
    val enrol: StateFlow<Enrolamiento> = _enrol

    // Login
    private val _cargandoLogin = MutableStateFlow(false)
    val cargandoLogin: StateFlow<Boolean> = _cargandoLogin
    private val _errorLogin = MutableStateFlow<String?>(null)
    val errorLogin: StateFlow<String?> = _errorLogin

    // Historial
    private val _historial = MutableStateFlow<List<ItemHistorial>>(emptyList())
    val historial: StateFlow<List<ItemHistorial>> = _historial
    private val _historialAviso = MutableStateFlow<String?>(null)
    val historialAviso: StateFlow<String?> = _historialAviso
    private val _cargandoHistorial = MutableStateFlow(false)
    val cargandoHistorial: StateFlow<Boolean> = _cargandoHistorial

    // Puerta
    private val _puertaEstado = MutableStateFlow<String?>(null)
    val puertaEstado: StateFlow<String?> = _puertaEstado
    private val _puertaCargando = MutableStateFlow(false)
    val puertaCargando: StateFlow<Boolean> = _puertaCargando
    private val _consola = MutableStateFlow<List<String>>(emptyList())
    val consola: StateFlow<List<String>> = _consola

    // Personas registradas (admin)
    private val _personas = MutableStateFlow<List<PersonaRegistrada>>(emptyList())
    val personas: StateFlow<List<PersonaRegistrada>> = _personas
    private val _cargandoPersonas = MutableStateFlow(false)
    val cargandoPersonas: StateFlow<Boolean> = _cargandoPersonas
    private val _personasAviso = MutableStateFlow<String?>(null)
    val personasAviso: StateFlow<String?> = _personasAviso

    private val muestras = mutableListOf<FloatArray>()
    private var ultimaMuestra = 0L
    private var nombre = ""

    val urlServidor: String get() = ApiClient.baseUrl

    init {
        almacen.leerUrl()?.let { ApiClient.baseUrl = it }
        viewModelScope.launch(Dispatchers.IO) { db.refrescarPendientes() }
        Sincronizacion.encolar(app)
        // Al recuperar la red se vacía la cola de eventos
        viewModelScope.launch { red.enLinea.drop(1).filter { it }.collect { Sincronizacion.encolar(app) } }
        viewModelScope.launch {
            serial.lineas.collect { l -> _consola.value = (_consola.value + l).takeLast(50) }
        }
    }

    // ---- Sesión ----
    fun iniciarSesion(usuario: String, contrasena: String, urlServidor: String = ApiClient.baseUrl) {
        if (_cargandoLogin.value) return
        validarCredenciales(usuario, contrasena)?.let { _errorLogin.value = it; return }
        val limpia = urlServidor.trim().trimEnd('/')
        if (!limpia.startsWith("http://") && !limpia.startsWith("https://")) {
            _errorLogin.value = "La URL del servidor debe empezar con http:// o https://"
            return
        }
        ApiClient.baseUrl = limpia
        almacen.guardarUrl(limpia)
        _cargandoLogin.value = true
        _errorLogin.value = null
        viewModelScope.launch {
            try {
                val s = ApiClient.login(usuario.trim(), contrasena)
                almacen.guardar(s)
                _sesion.value = s
                _pantalla.value = Pantalla.Escaner
                Sincronizacion.encolar(getApplication())
            } catch (e: ApiException) {
                _errorLogin.value = e.message
            } catch (e: Exception) {
                _errorLogin.value = "Respuesta inválida del servidor"
            } finally {
                _cargandoLogin.value = false
            }
        }
    }

    fun cerrarSesion(aviso: String? = null) {
        val token = _sesion.value?.token
        almacen.borrar()
        _sesion.value = null
        _pantalla.value = Pantalla.Login
        _errorLogin.value = aviso
        cerrarEnrolamiento()
        _historial.value = emptyList()
        _personas.value = emptyList()
        _personasAviso.value = null
        _puertaEstado.value = null
        serial.desconectar()
        if (token != null) viewModelScope.launch { ApiClient.logout(token) }
    }

    fun ir(destino: Pantalla) {
        if (_sesion.value == null) return
        if ((destino == Pantalla.Puerta || destino == Pantalla.Personas) && _sesion.value?.esAdmin != true) return
        if (destino == Pantalla.Historial) cargarLocal()
        if (destino == Pantalla.Personas) cargarPersonas()
        _pantalla.value = destino
    }

    /** Un 401 en cualquier llamada significa que el token ya no sirve. */
    private fun manejar(e: ApiException): String {
        if (e.codigo == 401) cerrarSesion("Tu sesión venció. Ingresa de nuevo")
        return e.message ?: "Error"
    }

    // ---- Escaneo ----
    /** La cámara solo analiza cuando hay algo que hacer. */
    fun debeAnalizar(): Boolean = _pantalla.value == Pantalla.Escaner && when (_enrol.value) {
        Enrolamiento.Cerrado -> _estado.value == Estado.Listo
        is Enrolamiento.Capturando -> true
        else -> false
    }

    fun onQr(contenido: String) {
        val token = _sesion.value?.token ?: return
        if (_enrol.value != Enrolamiento.Cerrado || _estado.value != Estado.Listo) return
        _estado.value = Estado.Validando
        viewModelScope.launch { resolver("qr", ApiClient.validar(contenido, token), contenido) }
    }

    fun onRostro(vector: FloatArray) {
        when (_enrol.value) {
            Enrolamiento.Cerrado -> {
                val token = _sesion.value?.token ?: return
                if (_estado.value != Estado.Listo) return
                _estado.value = Estado.Validando
                viewModelScope.launch {
                    val r = ApiClient.validarRostro(vector, token)
                    // Si la cara falla, se ofrece el QR como respaldo (salvo sin conexión, donde tampoco serviría)
                    resolver("rostro", if (r.permitido || r.sinConexion) r else r.copy(motivo = "${r.motivo}. Usa tu código QR"), null)
                }
            }
            is Enrolamiento.Capturando -> capturar(vector)
            else -> Unit
        }
    }

    private suspend fun resolver(metodo: String, r: Resultado, contenidoQr: String?) {
        if (r.sesionVencida) {
            _estado.value = Estado.Listo
            cerrarSesion("Tu sesión venció. Ingresa de nuevo")
            return
        }
        withContext(Dispatchers.IO) {
            // Fail-secure: sin conexión nunca se abre; el intento queda en cola para el servidor
            val evento = if (r.sinConexion) nuevoEvento("intento_sin_conexion", metodo, detalleOffline(metodo, contenidoQr)) else null
            if (evento != null) db.encolar(evento)
            db.guardarRegistro(
                Registro(
                    fechaMs = System.currentTimeMillis(), metodo = metodo, permitido = r.permitido && !r.sinConexion,
                    nombre = r.nombre, motivo = r.motivo, origen = if (r.sinConexion) "sin_conexion" else "servidor",
                    eventoUuid = evento?.uuid,
                ),
            )
        }
        if (r.sinConexion) Sincronizacion.encolar(getApplication())
        _estado.value = Estado.Respuesta(r)
        delay(3500)
        _estado.value = Estado.Listo
    }

    // ---- Enrolamiento (solo admin) ----
    fun abrirEnrolamiento() { if (_sesion.value?.esAdmin == true) _enrol.value = Enrolamiento.Formulario }
    fun cerrarEnrolamiento() { _enrol.value = Enrolamiento.Cerrado; muestras.clear() }

    /** Primero captura las 5 muestras consistentes; solo al final crea el usuario + rostros en una transacción. */
    fun iniciarEnrolamiento(nombrePersona: String) {
        if (_sesion.value?.esAdmin != true) return
        nombre = nombrePersona.trim()
        muestras.clear()
        ultimaMuestra = 0L
        _enrol.value = Enrolamiento.Capturando(0, MUESTRAS)
    }

    private fun capturar(vector: FloatArray) {
        val ahora = SystemClock.elapsedRealtime()
        if (ahora - ultimaMuestra < 700) return
        ultimaMuestra = ahora
        if (!muestraConsistente(muestras, vector)) {
            _enrol.value = Enrolamiento.Capturando(
                muestras.size,
                MUESTRAS,
                "Se detectó otro rostro. Mantén solo a $nombre frente a la cámara",
            )
            return
        }
        muestras.add(vector)
        _enrol.value = Enrolamiento.Capturando(muestras.size, MUESTRAS)
        if (muestras.size < MUESTRAS) return
        val token = _sesion.value?.token ?: return
        val capturadas = muestras.toList()
        _enrol.value = Enrolamiento.Preparando
        viewModelScope.launch {
            try {
                val u = ApiClient.crearUsuarioConRostro(token, nombre, capturadas)
                _enrol.value = Enrolamiento.Terminado(u.id, nombre, u.secreto)
            } catch (e: ApiException) {
                val m = manejar(e)
                if (_sesion.value != null) _enrol.value = Enrolamiento.Falla(m)
            } finally {
                muestras.clear()
            }
        }
    }

    // ---- Personas registradas (solo admin) ----
    fun cargarPersonas() {
        val token = _sesion.value?.token ?: return
        if (_cargandoPersonas.value) return
        _cargandoPersonas.value = true
        _personasAviso.value = null
        viewModelScope.launch {
            try {
                _personas.value = ApiClient.usuarios(token)
            } catch (e: ApiException) {
                val m = manejar(e)
                if (_sesion.value != null) _personasAviso.value = m
            } finally {
                _cargandoPersonas.value = false
            }
        }
    }

    fun borrarRostro(usuarioId: Int, nombrePersona: String) {
        val token = _sesion.value?.token ?: return
        if (_cargandoPersonas.value) return
        _cargandoPersonas.value = true
        _personasAviso.value = null
        viewModelScope.launch {
            try {
                val eliminados = ApiClient.borrarRostro(token, usuarioId)
                _personas.value = ApiClient.usuarios(token)
                _personasAviso.value = "Se eliminaron $eliminados vectores faciales de $nombrePersona"
            } catch (e: ApiException) {
                val m = manejar(e)
                if (_sesion.value != null) _personasAviso.value = m
            } finally {
                _cargandoPersonas.value = false
            }
        }
    }

    fun borrarUsuario(usuarioId: Int, nombrePersona: String) {
        val token = _sesion.value?.token ?: return
        if (_cargandoPersonas.value) return
        _cargandoPersonas.value = true
        _personasAviso.value = null
        viewModelScope.launch {
            try {
                ApiClient.borrarUsuario(token, usuarioId)
                _personas.value = ApiClient.usuarios(token)
                _personasAviso.value = "Se eliminó a $nombrePersona"
            } catch (e: ApiException) {
                val m = manejar(e)
                if (_sesion.value != null) _personasAviso.value = m
            } finally {
                _cargandoPersonas.value = false
            }
        }
    }

    // ---- Historial ----
    private fun cargarLocal() {
        viewModelScope.launch {
            _historial.value = withContext(Dispatchers.IO) { db.registros() }.map {
                ItemHistorial(
                    formatearFecha(it.fechaMs),
                    it.nombre ?: if (it.metodo == "qr") "Código QR" else "Rostro",
                    it.motivo, it.permitido, it.pendiente,
                )
            }
        }
    }

    fun actualizarDesdeServidor() {
        val token = _sesion.value?.token ?: return
        if (_cargandoHistorial.value) return
        _cargandoHistorial.value = true
        _historialAviso.value = null
        viewModelScope.launch {
            try {
                _historial.value = ApiClient.accesos(token).map { it.aItem() }
            } catch (e: ApiException) {
                val m = manejar(e)
                if (_sesion.value != null) {
                    cargarLocal()
                    _historialAviso.value = "$m. Mostrando el historial local"
                }
            } finally {
                _cargandoHistorial.value = false
            }
        }
    }

    private fun AccesoServidor.aItem() = ItemHistorial(
        parsearIso(fecha)?.let(::formatearFecha) ?: fecha,
        nombre ?: usuarioId?.let { "Usuario $it" } ?: "Desconocido",
        motivo, permitido, false,
    )

    // ---- Control de puerta ----
    fun ordenWifi(accion: String) {
        val token = _sesion.value?.token ?: return
        if (_puertaCargando.value) return
        _puertaCargando.value = true
        viewModelScope.launch {
            _puertaEstado.value = try {
                "Estado: " + ApiClient.puerta(token, accion)
            } catch (e: ApiException) {
                manejar(e)
            } finally {
                _puertaCargando.value = false
            }
        }
    }

    fun conectarSerial() = serial.conectar()
    fun desconectarSerial() = serial.desconectar()

    fun ordenSerial(c: Char) {
        viewModelScope.launch {
            if (!serial.enviar(c)) return@launch
            _consola.value = (_consola.value + "> $c").takeLast(50)
            withContext(Dispatchers.IO) { db.encolar(nuevoEvento("validacion", "serial", "orden $c por serial")) }
            Sincronizacion.encolar(getApplication())
        }
    }

    override fun onCleared() {
        red.detener()
        serial.liberar()
    }

    private companion object { const val MUESTRAS = 5 }
}
