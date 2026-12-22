package cl.inacap.accesoiot.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.PersonAdd
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import cl.inacap.accesoiot.ScanViewModel
import cl.inacap.accesoiot.data.PersonaRegistrada

@Composable
fun PantallaPersonas(
    vm: ScanViewModel,
    onVolver: () -> Unit,
    onEnrolar: () -> Unit,
) {
    val personas by vm.personas.collectAsState()
    val cargando by vm.cargandoPersonas.collectAsState()
    val aviso by vm.personasAviso.collectAsState()
    var confirmar by remember { mutableStateOf<PersonaRegistrada?>(null) }

    Column(
        Modifier.fillMaxSize().background(Fondo).statusBarsPadding().navigationBarsPadding()
            .padding(horizontal = 20.dp),
    ) {
        Row(Modifier.padding(vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onVolver) { Icon(Icons.AutoMirrored.Filled.ArrowBack, "Volver") }
            Text("Personas", fontSize = 22.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
            IconButton(onClick = vm::cargarPersonas, enabled = !cargando) {
                Icon(Icons.Default.Refresh, "Actualizar", tint = TextoSuave)
            }
        }
        if (cargando) LinearProgressIndicator(Modifier.fillMaxWidth())
        aviso?.let {
            Text(it, color = TextoSuave, fontSize = 13.sp, modifier = Modifier.padding(top = 8.dp))
        }
        Spacer(Modifier.height(12.dp))
        if (personas.isEmpty() && !cargando) {
            Text("Aún no hay personas registradas", color = TextoSuave, modifier = Modifier.weight(1f))
        } else {
            LazyColumn(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(8.dp),
                contentPadding = PaddingValues(bottom = 12.dp),
            ) {
                items(personas, key = { it.id }) { p ->
                    FilaPersona(p, cargando) { confirmar = p }
                }
            }
        }
        Button(
            onClick = onEnrolar,
            modifier = Modifier.fillMaxWidth().padding(bottom = 16.dp),
        ) {
            Icon(Icons.Default.PersonAdd, null, modifier = Modifier.size(18.dp))
            Spacer(Modifier.width(8.dp))
            Text("Enrolar nueva persona")
        }
    }

    confirmar?.let { p ->
        AlertDialog(
            onDismissRequest = { confirmar = null },
            title = { Text("Eliminar a ${p.nombre}") },
            text = {
                Text(
                    if (p.rostros > 0) {
                        "Tiene ${p.rostros} vectores faciales. Puedes borrar solo su rostro (mantiene su usuario/QR) o eliminar la persona completa. El historial de accesos se conserva."
                    } else {
                        "Se eliminará esta persona de la base de datos. El historial de accesos se conserva."
                    },
                )
            },
            confirmButton = {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (p.rostros > 0) {
                        TextButton(onClick = {
                            vm.borrarRostro(p.id, p.nombre)
                            confirmar = null
                        }) { Text("Solo rostro") }
                    }
                    TextButton(onClick = {
                        vm.borrarUsuario(p.id, p.nombre)
                        confirmar = null
                    }) { Text("Eliminar", color = Denegado) }
                }
            },
            dismissButton = {
                TextButton(onClick = { confirmar = null }) { Text("Cancelar") }
            },
        )
    }
}

@Composable
private fun FilaPersona(p: PersonaRegistrada, cargando: Boolean, onBorrar: () -> Unit) {
    val tieneRostro = p.rostros > 0
    val color = if (tieneRostro) Aprobado else TextoSuave
    Surface(shape = RoundedCornerShape(16.dp), color = Superficie, modifier = Modifier.fillMaxWidth()) {
        Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.width(5.dp).height(42.dp).background(color, RoundedCornerShape(4.dp)))
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(p.nombre, fontWeight = FontWeight.Bold, fontSize = 16.sp)
                Text(
                    "ID ${p.id} · " + if (tieneRostro) "${p.rostros} vectores guardados" else "Sin rostro registrado",
                    color = if (tieneRostro) Aprobado else TextoSuave,
                    fontSize = 13.sp,
                )
            }
            IconButton(onClick = onBorrar, enabled = !cargando) {
                Icon(Icons.Default.Delete, "Eliminar persona", tint = Denegado)
            }
        }
    }
}
