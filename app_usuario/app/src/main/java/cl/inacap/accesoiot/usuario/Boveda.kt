package cl.inacap.accesoiot.usuario

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

data class Credencial(val id: Int, val secreto: String)

/** Guarda la credencial cifrada con AES-GCM; la clave vive en Android Keystore y no es exportable. */
class Boveda(contexto: Context) {
    private val prefs = contexto.getSharedPreferences("boveda", Context.MODE_PRIVATE)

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

    fun guardar(c: Credencial) {
        val cifrador = Cipher.getInstance(TRANSFORMACION).apply { init(Cipher.ENCRYPT_MODE, clave()) }
        val cifrado = cifrador.doFinal("${c.id}:${c.secreto}".toByteArray())
        prefs.edit()
            .putString("iv", Base64.encodeToString(cifrador.iv, Base64.NO_WRAP))
            .putString("dato", Base64.encodeToString(cifrado, Base64.NO_WRAP))
            .apply()
    }

    fun leer(): Credencial? = runCatching {
        val iv = Base64.decode(prefs.getString("iv", null) ?: return null, Base64.NO_WRAP)
        val dato = Base64.decode(prefs.getString("dato", null) ?: return null, Base64.NO_WRAP)
        val cifrador = Cipher.getInstance(TRANSFORMACION).apply { init(Cipher.DECRYPT_MODE, clave(), GCMParameterSpec(128, iv)) }
        val (id, secreto) = String(cifrador.doFinal(dato)).split(":", limit = 2)
        Credencial(id.toInt(), secreto)
    }.getOrNull()

    fun borrar() = prefs.edit().clear().apply()

    private companion object {
        const val ALIAS = "acceso_totp"
        const val TRANSFORMACION = "AES/GCM/NoPadding"
    }
}
