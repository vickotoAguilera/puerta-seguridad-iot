package cl.inacap.accesoiot.ui

import android.annotation.SuppressLint
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageAnalysis
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CameraAlt
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.FlipCameraAndroid
import androidx.compose.material.icons.filled.Group
import androidx.compose.material.icons.filled.History
import androidx.compose.material.icons.filled.MeetingRoom
import androidx.compose.material.icons.automirrored.filled.Logout
import androidx.compose.material.icons.filled.PersonAdd
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import cl.inacap.accesoiot.Enrolamiento
import cl.inacap.accesoiot.Estado
import cl.inacap.accesoiot.Pantalla
import cl.inacap.accesoiot.ScanViewModel
import cl.inacap.accesoiot.face.AnalizadorFrames
import cl.inacap.accesoiot.face.FaceEmbedder
import java.util.concurrent.Executors

@Composable
fun PantallaEscaner(vm: ScanViewModel) {
    val estado by vm.estado.collectAsState()
    val enrol by vm.enrol.collectAsState()
    val sesion by vm.sesion.collectAsState()
    val enLinea by vm.enLinea.collectAsState()
    val pendientes by vm.pendientes.collectAsState()
    var frontal by remember { mutableStateOf(true) }

    Box(Modifier.fillMaxSize().background(Fondo)) {
        CamaraAnalizada(vm, frontal)
        MarcoEscaneo(estado)

        // Degradado oscuro: encabezado limpio; todos los botones viven abajo al alcance del pulgar
        Column(
            Modifier.fillMaxWidth()
                .background(Brush.verticalGradient(listOf(Color(0xE60B1020), Color(0x990B1020), Color.Transparent)))
                .statusBarsPadding().padding(horizontal = 24.dp, vertical = 16.dp),
        ) {
            Text("Control de Acceso", fontSize = 22.sp, fontWeight = FontWeight.Bold)
            Text(sesion?.let { "${it.nombre} · ${it.rol}" } ?: "", color = TextoSuave, fontSize = 14.sp)
            Spacer(Modifier.height(6.dp))
            IndicadorRed(enLinea, pendientes)
        }

        Column(
            Modifier.align(Alignment.BottomCenter)
                .fillMaxWidth()
                .background(Brush.verticalGradient(listOf(Color.Transparent, Color(0x990B1020), Color(0xE60B1020))))
                .navigationBarsPadding()
                .imePadding()
                .padding(horizontal = 16.dp, vertical = 12.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            if (enrol == Enrolamiento.Cerrado) {
                AnimatedContent(
                    targetState = estado,
                    transitionSpec = { (fadeIn() + slideInVertically { it / 3 }) togetherWith fadeOut() },
                    label = "panel",
                ) { e -> PanelEstado(e) }
                BarraAccionesInferior(
                    esAdmin = sesion?.esAdmin == true,
                    onCambiarCamara = { frontal = !frontal },
                    onEnrolar = vm::abrirEnrolamiento,
                    onPersonas = { vm.ir(Pantalla.Personas) },
                    onPuerta = { vm.ir(Pantalla.Puerta) },
                    onHistorial = { vm.ir(Pantalla.Historial) },
                    onSalir = { vm.cerrarSesion() },
                )
            } else {
                PanelEnrolar(enrol, vm)
            }
        }
    }
}

@Composable
private fun BarraAccionesInferior(
    esAdmin: Boolean,
    onCambiarCamara: () -> Unit,
    onEnrolar: () -> Unit,
    onPersonas: () -> Unit,
    onPuerta: () -> Unit,
    onHistorial: () -> Unit,
    onSalir: () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(24.dp),
        color = Superficie.copy(alpha = 0.95f),
        tonalElevation = 8.dp,
        modifier = Modifier.fillMaxWidth(),
    ) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 4.dp, vertical = 6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            BotonBarra(Icons.Default.FlipCameraAndroid, "Cámara", onCambiarCamara, Modifier.weight(1f))
            if (esAdmin) {
                BotonBarra(Icons.Default.PersonAdd, "Enrolar", onEnrolar, Modifier.weight(1f), acento = true)
                BotonBarra(Icons.Default.Group, "Personas", onPersonas, Modifier.weight(1f))
                BotonBarra(Icons.Default.MeetingRoom, "Puerta", onPuerta, Modifier.weight(1f))
            }
            BotonBarra(Icons.Default.History, "Historial", onHistorial, Modifier.weight(1f))
            BotonBarra(Icons.AutoMirrored.Filled.Logout, "Salir", onSalir, Modifier.weight(1f))
        }
    }
}

@Composable
private fun BotonBarra(
    icono: ImageVector,
    etiqueta: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    acento: Boolean = false,
) {
    val color = if (acento) Primario else Color.White
    Column(
        modifier = modifier
            .clip(RoundedCornerShape(16.dp))
            .clickable(onClick = onClick)
            .padding(vertical = 8.dp, horizontal = 2.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(2.dp),
    ) {
        Icon(icono, etiqueta, tint = color, modifier = Modifier.size(22.dp))
        Text(
            etiqueta,
            color = if (acento) Primario else TextoSuave,
            fontSize = 10.sp,
            fontWeight = if (acento) FontWeight.SemiBold else FontWeight.Normal,
            maxLines = 1,
            overflow = TextOverflow.Clip,
        )
    }
}

@Composable
private fun PanelEstado(e: Estado) {
    val (color, icono, titulo, detalle) = when (e) {
        Estado.Listo -> Cuatro(Primario, Icons.Default.CameraAlt, "Listo para escanear", "Esperando rostro o código…")
        Estado.Validando -> Cuatro(Primario, Icons.Default.CameraAlt, "Validando…", "Consultando al servidor")
        is Estado.Respuesta -> if (e.r.permitido)
            Cuatro(Aprobado, Icons.Default.Check, "Acceso aprobado", e.r.nombre ?: e.r.motivo)
        else
            Cuatro(Denegado, Icons.Default.Close, "Acceso denegado", e.r.motivo)
    }
    Surface(shape = RoundedCornerShape(28.dp), color = Superficie, tonalElevation = 6.dp, modifier = Modifier.fillMaxWidth()) {
        Row(Modifier.padding(20.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(
                Modifier.size(56.dp).clip(CircleShape).background(color.copy(alpha = 0.18f)),
                contentAlignment = Alignment.Center,
            ) {
                if (e == Estado.Validando) CircularProgressIndicator(Modifier.size(28.dp), color = color, strokeWidth = 3.dp)
                else Icon(icono, null, tint = color, modifier = Modifier.size(30.dp))
            }
            Spacer(Modifier.width(16.dp))
            Column {
                Text(titulo, fontSize = 20.sp, fontWeight = FontWeight.Bold, color = color)
                Text(detalle, color = TextoSuave, fontSize = 15.sp)
            }
        }
    }
}

private data class Cuatro<A, B, C, D>(val a: A, val b: B, val c: C, val d: D)

@Composable
private fun MarcoEscaneo(estado: Estado) {
    val color by animateColorAsState(
        when (estado) {
            is Estado.Respuesta -> if (estado.r.permitido) Aprobado else Denegado
            else -> Color.White
        }, label = "marco",
    )
    val barrido by rememberInfiniteTransition(label = "linea").animateFloat(
        0f, 1f, infiniteRepeatable(tween(2200, easing = LinearEasing), RepeatMode.Reverse), label = "y",
    )
    Canvas(Modifier.fillMaxSize()) {
        val lado = size.minDimension * 0.68f
        val tl = Offset((size.width - lado) / 2, (size.height - lado) / 2 - 40.dp.toPx())
        val largo = lado * 0.16f
        val ancho = 6.dp.toPx()
        fun esquina(x: Float, y: Float, dx: Float, dy: Float) {
            drawLine(color, Offset(x, y), Offset(x + dx * largo, y), ancho, StrokeCap.Round)
            drawLine(color, Offset(x, y), Offset(x, y + dy * largo), ancho, StrokeCap.Round)
        }
        esquina(tl.x, tl.y, 1f, 1f)
        esquina(tl.x + lado, tl.y, -1f, 1f)
        esquina(tl.x, tl.y + lado, 1f, -1f)
        esquina(tl.x + lado, tl.y + lado, -1f, -1f)
        if (estado == Estado.Listo) {
            val y = tl.y + lado * barrido
            drawRoundRect(Primario.copy(alpha = 0.9f), Offset(tl.x + 12.dp.toPx(), y), Size(lado - 24.dp.toPx(), 3.dp.toPx()), CornerRadius(4f))
        }
    }
}

@SuppressLint("UnsafeOptInUsageError")
@Composable
private fun CamaraAnalizada(vm: ScanViewModel, frontal: Boolean) {
    val dueño = LocalLifecycleOwner.current
    val contexto = LocalContext.current
    val ejecutor = remember { Executors.newSingleThreadExecutor() }
    val embedder = remember { FaceEmbedder(contexto) }
    val analizador = remember { AnalizadorFrames(embedder, vm::debeAnalizar, vm::onQr, vm::onRostro) }

    DisposableEffect(Unit) {
        onDispose {
            // La cámara está ligada a la actividad, no a esta pantalla: hay que soltarla al ir a Historial
            // o Control de puerta, si no sigue gastando batería y enviando cuadros a un ejecutor ya cerrado.
            val futuro = ProcessCameraProvider.getInstance(contexto)
            if (futuro.isDone) futuro.get().unbindAll()
            ejecutor.shutdown(); analizador.close(); embedder.close()
        }
    }

    AndroidView(
        modifier = Modifier.fillMaxSize(),
        factory = { ctx -> PreviewView(ctx) },
        update = { vista ->
            val futuro = ProcessCameraProvider.getInstance(vista.context)
            futuro.addListener({
                val proveedor = futuro.get()
                val preview = Preview.Builder().build().also { it.surfaceProvider = vista.surfaceProvider }
                val analisis = ImageAnalysis.Builder()
                    .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST).build()
                    .also { it.setAnalyzer(ejecutor, analizador) }
                proveedor.unbindAll()
                proveedor.bindToLifecycle(
                    dueño,
                    if (frontal) CameraSelector.DEFAULT_FRONT_CAMERA else CameraSelector.DEFAULT_BACK_CAMERA,
                    preview, analisis,
                )
            }, ContextCompat.getMainExecutor(vista.context))
        },
    )
}

@Composable
private fun PanelEnrolar(e: Enrolamiento, vm: ScanViewModel) {
    Surface(shape = RoundedCornerShape(28.dp), color = Superficie, tonalElevation = 6.dp, modifier = Modifier.fillMaxWidth()) {
        Column(
            Modifier.padding(20.dp).verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            when (e) {
                Enrolamiento.Formulario -> {
                    var nombre by remember { mutableStateOf("") }
                    var acepta by remember { mutableStateOf(false) }
                    Text("Enrolar persona", fontSize = 20.sp, fontWeight = FontWeight.Bold)
                    OutlinedTextField(
                        nombre, { nombre = it.take(120) }, label = { Text("Nombre de la persona") }, singleLine = true,
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Checkbox(acepta, { acepta = it })
                        Text("La persona autoriza el uso de su rostro para el control de acceso.", fontSize = 13.sp, color = TextoSuave)
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        OutlinedButton(onClick = vm::cerrarEnrolamiento, modifier = Modifier.weight(1f)) { Text("Cancelar") }
                        Button(
                            onClick = { vm.iniciarEnrolamiento(nombre) },
                            enabled = acepta && nombre.trim().length >= 2,
                            modifier = Modifier.weight(1f),
                        ) { Text("Capturar") }
                    }
                }
                Enrolamiento.Preparando -> Row(verticalAlignment = Alignment.CenterVertically) {
                    CircularProgressIndicator(Modifier.size(28.dp), strokeWidth = 3.dp)
                    Spacer(Modifier.width(16.dp))
                    Text("Procesando…", fontSize = 18.sp)
                }
                is Enrolamiento.Capturando -> {
                    Text("Mira a la cámara", fontSize = 20.sp, fontWeight = FontWeight.Bold)
                    Text("Gira levemente la cabeza entre capturas.", color = TextoSuave, fontSize = 14.sp)
                    e.aviso?.let {
                        Text(it, color = Denegado, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                    }
                    LinearProgressIndicator(progress = { e.n / e.total.toFloat() }, modifier = Modifier.fillMaxWidth())
                    Text("${e.n} de ${e.total}", color = TextoSuave)
                    TextButton(onClick = vm::cerrarEnrolamiento) { Text("Cancelar") }
                }
                is Enrolamiento.Terminado -> {
                    Text("Rostro registrado", fontSize = 20.sp, fontWeight = FontWeight.Bold, color = Aprobado)
                    Text("${e.nombre} · usuario N° ${e.id}")
                    Text("Clave de respaldo para el QR (entrégala solo a la persona):", color = TextoSuave, fontSize = 13.sp)
                    Text(e.secreto, fontFamily = FontFamily.Monospace, fontSize = 14.sp)
                    Button(onClick = vm::cerrarEnrolamiento, modifier = Modifier.fillMaxWidth()) { Text("Listo") }
                }
                is Enrolamiento.Falla -> {
                    Text("No se pudo enrolar", fontSize = 20.sp, fontWeight = FontWeight.Bold, color = Denegado)
                    Text(e.mensaje, color = TextoSuave)
                    Button(onClick = vm::abrirEnrolamiento, modifier = Modifier.fillMaxWidth()) { Text("Reintentar") }
                }
                Enrolamiento.Cerrado -> Unit
            }
        }
    }
}

@Composable
fun PermisoCamara(onPedir: () -> Unit) {
    Column(
        Modifier.fillMaxSize().background(Fondo).padding(32.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(Icons.Default.CameraAlt, null, tint = Primario, modifier = Modifier.size(64.dp))
        Spacer(Modifier.height(16.dp))
        Text("Necesitamos la cámara", fontSize = 22.sp, fontWeight = FontWeight.Bold)
        Text("Se usa para reconocer tu rostro y leer el código QR de acceso.", color = TextoSuave, textAlign = TextAlign.Center)
        Spacer(Modifier.height(24.dp))
        Button(onClick = onPedir) { Text("Permitir cámara") }
    }
}
