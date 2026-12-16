package cl.inacap.accesoiot.data

import android.content.Context
import androidx.work.BackoffPolicy
import androidx.work.CoroutineWorker
import androidx.work.Constraints
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import java.io.IOException
import java.util.concurrent.TimeUnit

/** Envía la cola de eventos al servidor en lotes de hasta 200 y borra los confirmados. */
class SincronizarWorker(contexto: Context, params: WorkerParameters) : CoroutineWorker(contexto, params) {
    override suspend fun doWork(): Result {
        val db = BaseLocal.obtener(applicationContext)
        // Sin sesión (o vencida) la cola se conserva hasta el próximo login
        val token = AlmacenSeguro(applicationContext).leer()?.token ?: return Result.success()
        while (true) {
            val lote = db.tomarLote(MAX_LOTE)
            if (lote.isEmpty()) return Result.success()
            val codigo = try {
                ApiClient.enviarLote(token, lote)
            } catch (e: IOException) {
                db.sumarIntento(lote.map { it.uuid })
                return Result.retry()
            }
            when {
                codigo in 200..299 -> db.borrarEventos(lote.map { it.uuid })
                codigo == 401 -> return Result.success()
                // 4xx distinto de 401: el lote es inválido y nunca se aceptará; se descarta para no trabar la cola
                codigo in 400..499 -> db.borrarEventos(lote.map { it.uuid })
                else -> { db.sumarIntento(lote.map { it.uuid }); return Result.retry() }
            }
        }
    }
}

object Sincronizacion {
    private const val NOMBRE = "sync_eventos"

    fun encolar(contexto: Context) {
        val pedido = OneTimeWorkRequestBuilder<SincronizarWorker>()
            .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
            .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 10, TimeUnit.SECONDS)
            .build()
        WorkManager.getInstance(contexto.applicationContext).enqueueUniqueWork(NOMBRE, ExistingWorkPolicy.KEEP, pedido)
    }
}
