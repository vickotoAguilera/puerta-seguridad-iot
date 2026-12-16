package cl.inacap.accesoiot.face

import android.graphics.Bitmap
import android.graphics.Matrix
import android.graphics.Rect
import android.os.SystemClock
import androidx.camera.core.ImageAnalysis
import androidx.camera.core.ImageProxy
import com.google.android.gms.tasks.Tasks
import com.google.mlkit.vision.barcode.BarcodeScannerOptions
import com.google.mlkit.vision.barcode.BarcodeScanning
import com.google.mlkit.vision.barcode.common.Barcode
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.face.FaceDetection
import com.google.mlkit.vision.face.FaceDetectorOptions
import kotlin.math.abs

/**
 * Por cada cuadro busca primero un QR; si no hay, busca un rostro frontal y
 * entrega su vector. Nunca guarda ni envía la imagen.
 */
class AnalizadorFrames(
    private val embedder: FaceEmbedder,
    private val activo: () -> Boolean,
    private val alQr: (String) -> Unit,
    private val alRostro: (FloatArray) -> Unit,
) : ImageAnalysis.Analyzer, AutoCloseable {

    private val lectorQr = BarcodeScanning.getClient(
        BarcodeScannerOptions.Builder().setBarcodeFormats(Barcode.FORMAT_QR_CODE).build(),
    )
    private val detectorCaras = FaceDetection.getClient(
        FaceDetectorOptions.Builder()
            .setPerformanceMode(FaceDetectorOptions.PERFORMANCE_MODE_FAST)
            .setMinFaceSize(0.3f)
            .build(),
    )
    private var ultimo = 0L

    override fun analyze(proxy: ImageProxy) {
        try {
            val ahora = SystemClock.elapsedRealtime()
            if (ahora - ultimo < INTERVALO_MS || !activo()) return
            ultimo = ahora

            val imagen = rotar(proxy.toBitmap(), proxy.imageInfo.rotationDegrees)
            val entrada = InputImage.fromBitmap(imagen, 0)

            Tasks.await(lectorQr.process(entrada)).firstOrNull()?.rawValue?.let { alQr(it); return }

            val cara = Tasks.await(detectorCaras.process(entrada))
                .filter { abs(it.headEulerAngleY) < 18f && abs(it.headEulerAngleZ) < 18f }
                .maxByOrNull { it.boundingBox.width() } ?: return
            alRostro(embedder.vector(recortar(imagen, cara.boundingBox)))
        } catch (_: Exception) {
            // un cuadro fallido no debe detener la cámara
        } finally {
            proxy.close()
        }
    }

    private fun rotar(b: Bitmap, grados: Int): Bitmap =
        if (grados == 0) b else Bitmap.createBitmap(b, 0, 0, b.width, b.height, Matrix().apply { postRotate(grados.toFloat()) }, true)

    private fun recortar(b: Bitmap, caja: Rect): Bitmap {
        val margen = (caja.width() * 0.1f).toInt()
        val x = (caja.left - margen).coerceAtLeast(0)
        val y = (caja.top - margen).coerceAtLeast(0)
        val w = (caja.width() + 2 * margen).coerceAtMost(b.width - x)
        val h = (caja.height() + 2 * margen).coerceAtMost(b.height - y)
        return Bitmap.createBitmap(b, x, y, w, h)
    }

    override fun close() {
        lectorQr.close()
        detectorCaras.close()
    }

    private companion object {
        const val INTERVALO_MS = 350L
    }
}
