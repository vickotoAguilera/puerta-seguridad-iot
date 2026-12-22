package cl.inacap.accesoiot.data

import org.junit.Assert.*
import org.junit.Test
import java.io.IOException
import java.net.SocketTimeoutException

class PoliticasTest {
    @Test fun backoffEs500_1000_2000() {
        assertEquals(500L, esperaBackoff(1))
        assertEquals(1000L, esperaBackoff(2))
        assertEquals(2000L, esperaBackoff(3))
    }

    @Test fun soloSeReintentaAnteFallasDeRed() {
        assertTrue(debeReintentar(IOException("sin red")))
        assertTrue(debeReintentar(SocketTimeoutException()))
        assertFalse(debeReintentar(IllegalStateException()))
        for (c in listOf(401, 403, 422, 400, 404, 500)) {
            assertFalse("HTTP $c no se reintenta", debeReintentar(null, c))
            assertFalse(debeReintentar(IOException(), c))
        }
    }

    @Test fun colaSeRecortaA500() {
        assertEquals(0, filasASobrar(499))
        assertEquals(0, filasASobrar(500))
        assertEquals(1, filasASobrar(501))
        assertEquals(100, filasASobrar(600))
    }

    @Test fun loteTieneCamposYFechaConZona() {
        val e = Evento("123e4567-e89b-12d3-a456-426614174000", "intento_sin_conexion", "qr", "QR de usuario 7", fechaIso(0L))
        val lote = construirLote(listOf(e))
        val o = lote.getJSONArray("eventos").getJSONObject(0)
        assertEquals(setOf("uuid", "tipo", "metodo", "detalle", "fecha"), o.keys().asSequence().toSet())
        assertEquals(e.uuid, o.getString("uuid"))
        assertEquals("intento_sin_conexion", o.getString("tipo"))
        assertEquals("qr", o.getString("metodo"))
        assertTrue(o.getString("fecha").matches(Regex("\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}(Z|[+-]\\d{2}:\\d{2})")))
    }

    @Test fun loteSeLimitaA200YDetalleA120() {
        val e = nuevoEvento("validacion", "serial", "x".repeat(300))
        assertEquals(120, e.detalle.length)
        assertEquals(36, e.uuid.length)
        assertEquals(200, construirLote(List(250) { e }).getJSONArray("eventos").length())
    }

    @Test fun detalleOfflineNuncaIncluyeElCodigo() {
        val d = detalleOffline("qr", "ACC1:7:123456")
        assertEquals("QR de usuario 7", d)
        assertFalse(d.contains("123456"))
        assertFalse(detalleOffline("qr", "basura:123456").contains("123456"))
        assertEquals("rostro", detalleOffline("rostro"))
    }

    @Test fun fechaIsoDelServidorSeInterpreta() {
        assertEquals(parsearIso("2026-01-01T00:00:00Z"), parsearIso("2026-01-01T00:00:00.123456"))
        assertEquals(parsearIso("2026-01-01T00:00:00Z"), parsearIso("2025-12-31T21:00:00-03:00"))
        assertNull(parsearIso("no es fecha"))
    }

    @Test fun credencialesSeValidanPorLargo() {
        assertNotNull(validarCredenciales("ab", "12345678"))
        assertNotNull(validarCredenciales("admin", "corta"))
        assertNull(validarCredenciales("admin", "12345678"))
    }

    @Test fun similitudYConsistenciaDetectanOtroRostro() {
        val a = floatArrayOf(1f, 0f, 0f)
        val aParecido = floatArrayOf(0.95f, 0.31f, 0f)
        val bDistinto = floatArrayOf(0f, 1f, 0f)
        assertEquals(1f, similitudCoseno(a, a), 0.001f)
        assertEquals(0f, similitudCoseno(a, bDistinto), 0.001f)
        assertEquals(0f, similitudCoseno(floatArrayOf(0f, 0f), a), 0.001f)
        assertTrue(muestraConsistente(emptyList(), a))
        assertTrue(muestraConsistente(listOf(a), aParecido))
        assertFalse(muestraConsistente(listOf(a, aParecido), bDistinto))
    }
}
