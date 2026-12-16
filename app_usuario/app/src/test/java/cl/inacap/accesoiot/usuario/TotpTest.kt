package cl.inacap.accesoiot.usuario

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** Vectores oficiales del RFC 6238 (SHA-1), recortados a 6 dígitos como los usa pyotp. */
class TotpTest {
    // "12345678901234567890" en Base32
    private val secreto = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"

    @Test fun vectoresRfc6238() {
        mapOf(
            59L to "287082",
            1111111109L to "081804",
            1111111111L to "050471",
            1234567890L to "005924",
            2000000000L to "279037",
        ).forEach { (segundos, esperado) ->
            assertEquals("t=$segundos", esperado, Totp.codigo(secreto, segundos * 1000))
        }
    }

    @Test fun mismoCodigoDentroDelPeriodo() {
        assertEquals(Totp.codigo(secreto, 30_000), Totp.codigo(secreto, 59_999))
    }

    @Test fun cambiaAlPasarElPeriodo() {
        assertTrue(Totp.codigo(secreto, 59_999) != Totp.codigo(secreto, 60_000))
    }

    @Test fun segundosRestantes() {
        assertEquals(30, Totp.segundosRestantes(60_000))
        assertEquals(1, Totp.segundosRestantes(89_000))
    }

    @Test fun rechazaSecretoInvalido() {
        assertFalse(Totp.esValido("clave-con-simbolos!"))
        assertFalse(Totp.esValido(""))
        assertTrue(Totp.esValido(secreto))
    }
}
