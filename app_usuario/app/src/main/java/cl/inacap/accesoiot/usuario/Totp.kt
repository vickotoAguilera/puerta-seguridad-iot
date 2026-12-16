package cl.inacap.accesoiot.usuario

import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

/** TOTP RFC 6238 (SHA-1, 6 dígitos, 30 s): compatible con pyotp del servidor. */
object Totp {
    const val PERIODO = 30L

    fun codigo(secretoBase32: String, ahoraMs: Long = System.currentTimeMillis()): String {
        val contador = ahoraMs / 1000 / PERIODO
        val msg = ByteArray(8) { i -> (contador shr (56 - 8 * i)).toByte() }
        val mac = Mac.getInstance("HmacSHA1").apply { init(SecretKeySpec(decodificar(secretoBase32), "HmacSHA1")) }
        val h = mac.doFinal(msg)
        val o = h.last().toInt() and 0x0F
        val bin = ((h[o].toInt() and 0x7F) shl 24) or ((h[o + 1].toInt() and 0xFF) shl 16) or
            ((h[o + 2].toInt() and 0xFF) shl 8) or (h[o + 3].toInt() and 0xFF)
        return (bin % 1_000_000).toString().padStart(6, '0')
    }

    fun segundosRestantes(ahoraMs: Long = System.currentTimeMillis()): Int =
        (PERIODO - (ahoraMs / 1000) % PERIODO).toInt()

    fun esValido(secretoBase32: String): Boolean =
        runCatching { decodificar(secretoBase32).isNotEmpty() }.getOrDefault(false)

    private fun decodificar(s: String): ByteArray {
        val alfabeto = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
        val limpio = s.uppercase().filter { it != '=' && !it.isWhitespace() }
        var buffer = 0
        var bits = 0
        val salida = ArrayList<Byte>()
        for (c in limpio) {
            val v = alfabeto.indexOf(c)
            require(v >= 0) { "Carácter inválido" }
            buffer = (buffer shl 5) or v
            bits += 5
            if (bits >= 8) {
                salida.add((buffer shr (bits - 8)).toByte())
                bits -= 8
                buffer = buffer and ((1 shl bits) - 1)
            }
        }
        return salida.toByteArray()
    }
}
