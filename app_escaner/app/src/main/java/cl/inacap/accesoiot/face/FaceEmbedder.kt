package cl.inacap.accesoiot.face

import android.content.Context
import android.graphics.Bitmap
import org.tensorflow.lite.Interpreter
import java.io.FileInputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.channels.FileChannel
import kotlin.math.sqrt

/** Convierte un recorte de rostro en un vector (FaceNet). Corre 100% en el celular. */
class FaceEmbedder(contexto: Context) : AutoCloseable {
    private val interprete: Interpreter
    private val lado: Int
    private val dimension: Int

    init {
        val fd = contexto.assets.openFd("facenet.tflite")
        val modelo = FileInputStream(fd.fileDescriptor).channel
            .map(FileChannel.MapMode.READ_ONLY, fd.startOffset, fd.declaredLength)
        interprete = Interpreter(modelo, Interpreter.Options().setNumThreads(2))
        lado = interprete.getInputTensor(0).shape()[1]
        dimension = interprete.getOutputTensor(0).shape()[1]
    }

    fun vector(rostro: Bitmap): FloatArray {
        val escalado = Bitmap.createScaledBitmap(rostro, lado, lado, true)
        val pixeles = IntArray(lado * lado)
        escalado.getPixels(pixeles, 0, lado, 0, 0, lado, lado)

        // Estandarización por imagen, como espera FaceNet
        val canales = FloatArray(pixeles.size * 3)
        pixeles.forEachIndexed { i, p ->
            canales[i * 3] = ((p shr 16) and 0xFF).toFloat()
            canales[i * 3 + 1] = ((p shr 8) and 0xFF).toFloat()
            canales[i * 3 + 2] = (p and 0xFF).toFloat()
        }
        val media = canales.average().toFloat()
        val desv = sqrt(canales.fold(0f) { a, v -> a + (v - media) * (v - media) } / canales.size)
            .coerceAtLeast(1f / sqrt(canales.size.toFloat()))

        val entrada = ByteBuffer.allocateDirect(4 * canales.size).order(ByteOrder.nativeOrder())
        canales.forEach { entrada.putFloat((it - media) / desv) }
        entrada.rewind()

        val salida = Array(1) { FloatArray(dimension) }
        interprete.run(entrada, salida)
        return salida[0]
    }

    override fun close() = interprete.close()
}
