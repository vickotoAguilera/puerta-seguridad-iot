package cl.inacap.accesoiot.usuario

import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.animation.Crossfade
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.QrCode2
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.google.zxing.BarcodeFormat
import com.google.zxing.EncodeHintType
import com.google.zxing.qrcode.QRCodeWriter
import kotlinx.coroutines.delay

private val Fondo = Color(0xFF0B1020)
private val Superficie = Color(0xFF151C33)
private val Primario = Color(0xFF4F8CFF)
private val Aviso = Color(0xFFF59E0B)
private val TextoSuave = Color(0xFF9AA5C4)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // FLAG_SECURE en release: impide capturas de pantalla (el QR y el secreto son credenciales).
        // En debug se permite capturar para evidencias del informe.
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        if (!BuildConfig.DEBUG) window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        val boveda = Boveda(applicationContext)
        setContent {
            MaterialTheme(
                colorScheme = darkColorScheme(primary = Primario, background = Fondo, surface = Superficie),
            ) {
                var credencial by remember { mutableStateOf(boveda.leer()) }
                Box(Modifier.fillMaxSize().background(Fondo).statusBarsPadding().navigationBarsPadding()) {
                    Crossfade(credencial, label = "pantalla") { c ->
                        if (c == null) {
                            PantallaConfiguracion { boveda.guardar(it); credencial = it }
                        } else {
                            PantallaQr(c) { boveda.borrar(); credencial = null }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun PantallaConfiguracion(onGuardar: (Credencial) -> Unit) {
    var id by remember { mutableStateOf(BuildConfig.DEMO_ID) }
    var secreto by remember { mutableStateOf(BuildConfig.DEMO_SECRETO) }
    val valido = id.toIntOrNull() != null && secreto.length >= 16 && Totp.esValido(secreto)

    Column(
        Modifier.fillMaxSize().padding(28.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(Icons.Default.QrCode2, null, tint = Primario, modifier = Modifier.size(64.dp))
        Spacer(Modifier.height(12.dp))
        Text("Activa tu acceso", fontSize = 24.sp, fontWeight = FontWeight.Bold, color = Color.White)
        Text(
            "Ingresa los datos que te entregó el administrador.",
            color = TextoSuave, textAlign = TextAlign.Center, modifier = Modifier.padding(top = 4.dp, bottom = 24.dp),
        )
        OutlinedTextField(
            id, { id = it.filter(Char::isDigit).take(9) }, label = { Text("Número de usuario") },
            singleLine = true, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
            modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(12.dp))
        OutlinedTextField(
            secreto, { secreto = it.uppercase().filter { c -> c.isLetterOrDigit() }.take(64) },
            label = { Text("Clave secreta") }, singleLine = true, modifier = Modifier.fillMaxWidth(),
            visualTransformation = PasswordVisualTransformation(),
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password, autoCorrect = false),
        )
        Spacer(Modifier.height(24.dp))
        Button(
            onClick = { onGuardar(Credencial(id.toInt(), secreto)) },
            enabled = valido, modifier = Modifier.fillMaxWidth().height(52.dp), shape = RoundedCornerShape(16.dp),
        ) { Text("Activar", fontSize = 16.sp) }
    }
}

@Composable
private fun PantallaQr(c: Credencial, onBorrar: () -> Unit) {
    var ahora by remember { mutableLongStateOf(System.currentTimeMillis()) }
    LaunchedEffect(Unit) { while (true) { ahora = System.currentTimeMillis(); delay(250) } }

    val codigo = Totp.codigo(c.secreto, ahora)
    val restante = Totp.segundosRestantes(ahora)
    val contenido = "ACC1:${c.id}:$codigo"
    val matriz = remember(contenido) {
        QRCodeWriter().encode(contenido, BarcodeFormat.QR_CODE, 0, 0, mapOf(EncodeHintType.MARGIN to 0))
    }
    val porVencer = restante <= 5

    var confirmar by remember { mutableStateOf(false) }

    Column(
        Modifier.fillMaxSize().padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center,
    ) {
        Text("Mi acceso", fontSize = 24.sp, fontWeight = FontWeight.Bold, color = Color.White)
        Text("Muestra este código en el lector", color = TextoSuave, modifier = Modifier.padding(bottom = 24.dp))

        Surface(shape = RoundedCornerShape(28.dp), color = Color.White, modifier = Modifier.fillMaxWidth(0.85f).aspectRatio(1f)) {
            Canvas(Modifier.padding(24.dp)) {
                val n = matriz.width
                val celda = size.minDimension / n
                for (y in 0 until n) for (x in 0 until n) {
                    if (matriz[x, y]) drawRect(Color.Black, Offset(x * celda, y * celda), Size(celda + 0.5f, celda + 0.5f))
                }
            }
        }

        Spacer(Modifier.height(24.dp))
        Box(contentAlignment = Alignment.Center, modifier = Modifier.size(64.dp)) {
            val color = if (porVencer) Aviso else Primario
            Canvas(Modifier.fillMaxSize()) {
                val trazo = Stroke(6.dp.toPx(), cap = StrokeCap.Round)
                drawArc(color.copy(alpha = 0.2f), 0f, 360f, false, style = trazo)
                drawArc(color, -90f, 360f * (restante - (ahora % 1000) / 1000f) / Totp.PERIODO, false, style = trazo)
            }
            Text("$restante", color = color, fontWeight = FontWeight.Bold, fontSize = 20.sp)
        }
        Text("Se renueva solo", color = TextoSuave, fontSize = 13.sp, modifier = Modifier.padding(top = 8.dp))
        Text(
            codigo.chunked(3).joinToString(" "), color = Color.White, fontSize = 22.sp,
            fontFamily = FontFamily.Monospace, modifier = Modifier.padding(top = 4.dp),
        )

        Spacer(Modifier.height(24.dp))
        TextButton(onClick = { confirmar = true }) { Text("Quitar credencial de este equipo", color = TextoSuave) }
    }

    if (confirmar) AlertDialog(
        onDismissRequest = { confirmar = false },
        title = { Text("¿Quitar credencial?") },
        text = { Text("Tendrás que volver a ingresar tus datos para generar el QR.") },
        confirmButton = { TextButton(onClick = onBorrar) { Text("Quitar") } },
        dismissButton = { TextButton(onClick = { confirmar = false }) { Text("Cancelar") } },
    )
}
