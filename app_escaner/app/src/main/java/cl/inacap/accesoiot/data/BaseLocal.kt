package cl.inacap.accesoiot.data

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

data class Registro(
    val id: Long = 0,
    val fechaMs: Long,
    val metodo: String,
    val permitido: Boolean,
    val nombre: String?,
    val motivo: String,
    val origen: String, // "servidor" | "sin_conexion"
    val eventoUuid: String? = null,
    val pendiente: Boolean = false,
)

/** SQLite local: historial de validaciones y cola de eventos por sincronizar. Llamar desde un hilo de fondo. */
class BaseLocal private constructor(contexto: Context) : SQLiteOpenHelper(contexto, "escaner.db", null, 1) {
    private val _pendientes = MutableStateFlow(0)
    val pendientes: StateFlow<Int> = _pendientes

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL(
            "CREATE TABLE registros (id INTEGER PRIMARY KEY AUTOINCREMENT, fecha INTEGER NOT NULL, metodo TEXT NOT NULL, " +
                "permitido INTEGER NOT NULL, nombre TEXT, motivo TEXT NOT NULL, origen TEXT NOT NULL, evento_uuid TEXT)",
        )
        db.execSQL(
            "CREATE TABLE cola_eventos (uuid TEXT PRIMARY KEY, tipo TEXT NOT NULL, metodo TEXT NOT NULL, " +
                "detalle TEXT NOT NULL, fecha TEXT NOT NULL, intentos INTEGER NOT NULL DEFAULT 0)",
        )
    }

    override fun onUpgrade(db: SQLiteDatabase, antes: Int, ahora: Int) = Unit

    @Synchronized
    fun guardarRegistro(r: Registro) {
        val db = writableDatabase
        db.insert(
            "registros", null,
            ContentValues().apply {
                put("fecha", r.fechaMs); put("metodo", r.metodo); put("permitido", if (r.permitido) 1 else 0)
                put("nombre", r.nombre); put("motivo", r.motivo); put("origen", r.origen); put("evento_uuid", r.eventoUuid)
            },
        )
        db.execSQL("DELETE FROM registros WHERE id <= (SELECT MAX(id) FROM registros) - $MAX_REGISTROS")
    }

    @Synchronized
    fun registros(limite: Int = 200): List<Registro> {
        val lista = mutableListOf<Registro>()
        readableDatabase.rawQuery(
            "SELECT r.id, r.fecha, r.metodo, r.permitido, r.nombre, r.motivo, r.origen, r.evento_uuid, c.uuid IS NOT NULL " +
                "FROM registros r LEFT JOIN cola_eventos c ON c.uuid = r.evento_uuid ORDER BY r.id DESC LIMIT ?",
            arrayOf(limite.toString()),
        ).use { c ->
            while (c.moveToNext()) {
                lista += Registro(
                    c.getLong(0), c.getLong(1), c.getString(2), c.getInt(3) == 1, c.getString(4),
                    c.getString(5), c.getString(6), c.getString(7), c.getInt(8) == 1,
                )
            }
        }
        return lista
    }

    @Synchronized
    fun encolar(e: Evento) {
        val db = writableDatabase
        db.insertWithOnConflict(
            "cola_eventos", null,
            ContentValues().apply {
                put("uuid", e.uuid); put("tipo", e.tipo); put("metodo", e.metodo)
                put("detalle", e.detalle); put("fecha", e.fecha); put("intentos", e.intentos)
            },
            SQLiteDatabase.CONFLICT_IGNORE,
        )
        val sobran = filasASobrar(contar(db))
        if (sobran > 0) {
            db.execSQL("DELETE FROM cola_eventos WHERE rowid IN (SELECT rowid FROM cola_eventos ORDER BY rowid ASC LIMIT $sobran)")
        }
        _pendientes.value = contar(db)
    }

    @Synchronized
    fun tomarLote(max: Int = MAX_LOTE): List<Evento> {
        val lista = mutableListOf<Evento>()
        readableDatabase.rawQuery(
            "SELECT uuid, tipo, metodo, detalle, fecha, intentos FROM cola_eventos ORDER BY rowid ASC LIMIT ?",
            arrayOf(max.toString()),
        ).use { c ->
            while (c.moveToNext()) lista += Evento(c.getString(0), c.getString(1), c.getString(2), c.getString(3), c.getString(4), c.getInt(5))
        }
        return lista
    }

    @Synchronized
    fun borrarEventos(uuids: List<String>) {
        val db = writableDatabase
        uuids.chunked(100).forEach { grupo ->
            db.delete("cola_eventos", "uuid IN (${grupo.joinToString(",") { "?" }})", grupo.toTypedArray())
        }
        _pendientes.value = contar(db)
    }

    @Synchronized
    fun sumarIntento(uuids: List<String>) {
        val db = writableDatabase
        uuids.chunked(100).forEach { grupo ->
            db.execSQL("UPDATE cola_eventos SET intentos = intentos + 1 WHERE uuid IN (${grupo.joinToString(",") { "?" }})", grupo.toTypedArray())
        }
    }

    @Synchronized
    fun refrescarPendientes() { _pendientes.value = contar(readableDatabase) }

    private fun contar(db: SQLiteDatabase): Int =
        db.rawQuery("SELECT COUNT(*) FROM cola_eventos", null).use { it.moveToFirst(); it.getInt(0) }

    companion object {
        private const val MAX_REGISTROS = 1000
        @Volatile private var instancia: BaseLocal? = null

        fun obtener(contexto: Context): BaseLocal =
            instancia ?: synchronized(this) { instancia ?: BaseLocal(contexto.applicationContext).also { instancia = it } }
    }
}
