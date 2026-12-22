package cl.inacap.accesoiot.ui

import cl.inacap.accesoiot.BuildConfig
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material.icons.filled.VisibilityOff
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import cl.inacap.accesoiot.data.validarCredenciales

@Composable
fun PantallaLogin(urlInicial: String, cargando: Boolean, error: String?, onIngresar: (String, String, String) -> Unit) {
    var urlServidor by remember { mutableStateOf(urlInicial) }
    var usuario by remember { mutableStateOf(BuildConfig.DEMO_USUARIO) }
    var clave by remember { mutableStateOf(BuildConfig.DEMO_CLAVE) }
    var visible by remember { mutableStateOf(false) }
    val invalido = validarCredenciales(usuario, clave)

    Column(
        Modifier.fillMaxSize().background(Fondo).statusBarsPadding().navigationBarsPadding().imePadding()
            .verticalScroll(rememberScrollState()).padding(32.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(Icons.Default.Lock, null, tint = Primario, modifier = Modifier.size(56.dp))
        Spacer(Modifier.height(12.dp))
        Text("Control de Acceso", fontSize = 24.sp, fontWeight = FontWeight.Bold)
        Text("Ingresa con tu cuenta de operador", color = TextoSuave, fontSize = 14.sp)
        Spacer(Modifier.height(24.dp))
        OutlinedTextField(
            urlServidor, { urlServidor = it.take(120) }, label = { Text("Servidor (URL)") },
            placeholder = { Text("http://192.168.1.103:8000") }, singleLine = true,
            enabled = !cargando, modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(12.dp))
        OutlinedTextField(
            usuario, { usuario = it.take(40) }, label = { Text("Usuario") }, singleLine = true,
            enabled = !cargando, modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(12.dp))
        OutlinedTextField(
            clave, { clave = it.take(128) }, label = { Text("Contraseña") }, singleLine = true, enabled = !cargando,
            visualTransformation = if (visible) VisualTransformation.None else PasswordVisualTransformation(),
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
            trailingIcon = {
                IconButton(onClick = { visible = !visible }) {
                    Icon(if (visible) Icons.Default.VisibilityOff else Icons.Default.Visibility, if (visible) "Ocultar contraseña" else "Mostrar contraseña")
                }
            },
            modifier = Modifier.fillMaxWidth(),
        )
        if (error != null) {
            Spacer(Modifier.height(12.dp))
            Text(error, color = Denegado, fontSize = 14.sp)
        } else if (invalido != null && (usuario.isNotEmpty() || clave.isNotEmpty())) {
            Spacer(Modifier.height(12.dp))
            Text(invalido, color = TextoSuave, fontSize = 13.sp)
        }
        Spacer(Modifier.height(20.dp))
        Button(
            onClick = { onIngresar(usuario, clave, urlServidor) },
            enabled = !cargando && invalido == null,
            modifier = Modifier.fillMaxWidth().height(52.dp),
        ) {
            if (cargando) CircularProgressIndicator(Modifier.size(22.dp), strokeWidth = 3.dp) else Text("Ingresar")
        }
    }
}
