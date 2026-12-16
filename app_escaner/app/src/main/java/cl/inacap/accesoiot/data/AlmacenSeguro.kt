package cl.inacap.accesoiot.data

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONObject
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

data class Sesion(val token: String, val nombre: String, val rol: String, val expira: String) {
    val esAdmin get() = rol == "admin"
    fun vigente(ahoraMs: Long = System.currentTimeMillis()): Boolean = (parsearIso(expira) ?: 0L) > ahoraMs
}

/** Guarda la sesión cifrada con AES-GCM; la clave vive en Android Keystore y no es exportable. Nunca guarda la contraseña. */
class AlmacenSeguro(contexto: Context) {
    private val prefs = contexto.applicationContext.getSharedPreferences("sesion", Context.MODE_PRIVATE)
    private val prefsConfig = contexto.applicationContext.getSharedPreferences("config", Context.MODE_PRIVATE)

    fun guardarUrl(url: String) {
        prefsConfig.edit().putString("url_servidor", url.trim().trimEnd('/')).apply()
    }

    fun leerUrl(): String? = prefsConfig.getString("url_servidor", null)?.takeIf { it.isNotBlank() }

    private fun clave(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getKey(ALIAS, null) as? SecretKey)?.let { return it }
        val gen = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        gen.init(
            KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .build(),
        )
        return gen.generateKey()
    }

    fun guardar(s: Sesion) {
        val json = JSONObject().put("t", s.token).put("n", s.nombre).put("r", s.rol).put("e", s.expira)
        val cifrador = Cipher.getInstance(TRANSFORMACION).apply { init(Cipher.ENCRYPT_MODE, clave()) }
        val cifrado = cifrador.doFinal(json.toString().toByteArray())
        prefs.edit()
            .putString("iv", Base64.encodeToString(cifrador.iv, Base64.NO_WRAP))
            .putString("dato", Base64.encodeToString(cifrado, Base64.NO_WRAP))
            .apply()
    }

    /** La sesión guardada, o null si no hay, no se puede descifrar o ya venció (en ese caso se borra). */
    fun leer(): Sesion? {
        val s = runCatching {
            val iv = Base64.decode(prefs.getString("iv", null) ?: return null, Base64.NO_WRAP)
            val dato = Base64.decode(prefs.getString("dato", null) ?: return null, Base64.NO_WRAP)
            val cifrador = Cipher.getInstance(TRANSFORMACION).apply { init(Cipher.DECRYPT_MODE, clave(), GCMParameterSpec(128, iv)) }
            val j = JSONObject(String(cifrador.doFinal(dato)))
            Sesion(j.getString("t"), j.getString("n"), j.getString("r"), j.getString("e"))
        }.getOrNull()
        if (s == null || !s.vigente()) {
            if (s != null || prefs.contains("dato")) borrar()
            return null
        }
        return s
    }

    fun borrar() = prefs.edit().clear().apply()

    private companion object {
        const val ALIAS = "sesion_escaner"
        const val TRANSFORMACION = "AES/GCM/NoPadding"
    }
}
