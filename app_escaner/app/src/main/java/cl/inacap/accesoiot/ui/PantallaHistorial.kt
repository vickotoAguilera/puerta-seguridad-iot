package cl.inacap.accesoiot.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import cl.inacap.accesoiot.ScanViewModel

@Composable
fun PantallaHistorial(vm: ScanViewModel, onVolver: () -> Unit) {
    val items by vm.historial.collectAsState()
    val aviso by vm.historialAviso.collectAsState()
    val cargando by vm.cargandoHistorial.collectAsState()
    val enLinea by vm.enLinea.collectAsState()
    val pendientes by vm.pendientes.collectAsState()

    Column(Modifier.fillMaxSize().background(Fondo).statusBarsPadding().navigationBarsPadding().padding(horizontal = 20.dp)) {
        Row(Modifier.padding(vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onVolver) { Icon(Icons.AutoMirrored.Filled.ArrowBack, "Volver") }
            Text("Historial", fontSize = 22.sp, fontWeight = FontWeight.Bold)
        }
        IndicadorRed(enLinea, pendientes)
        Spacer(Modifier.height(12.dp))
        Button(onClick = vm::actualizarDesdeServidor, enabled = !cargando && enLinea, modifier = Modifier.fillMaxWidth()) {
            if (cargando) CircularProgressIndicator(Modifier.size(20.dp), strokeWidth = 2.dp) else Text("Actualizar desde servidor")
        }
        if (aviso != null) Text(aviso!!, color = TextoSuave, fontSize = 13.sp, modifier = Modifier.padding(top = 8.dp))
        Spacer(Modifier.height(12.dp))
        if (items.isEmpty()) {
            Text("Aún no hay registros", color = TextoSuave)
        } else {
            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp), contentPadding = PaddingValues(bottom = 16.dp)) {
                items(items) { FilaHistorial(it) }
            }
        }
    }
}

@Composable
private fun FilaHistorial(i: cl.inacap.accesoiot.ItemHistorial) {
    val color = if (i.permitido) Aprobado else Denegado
    Surface(shape = RoundedCornerShape(16.dp), color = Superficie, modifier = Modifier.fillMaxWidth()) {
        Row {
            Box(Modifier.width(6.dp).height(72.dp).background(color))
            Column(Modifier.padding(12.dp)) {
                Row {
                    Text(i.titulo, fontWeight = FontWeight.Bold, color = color, modifier = Modifier.weight(1f))
                    Text(if (i.permitido) "Aprobado" else "Denegado", color = color, fontSize = 12.sp)
                }
                Text(i.detalle, fontSize = 14.sp)
                Text(i.fecha, color = TextoSuave, fontSize = 12.sp)
                if (i.pendiente) Text("pendiente de sincronizar", color = TextoSuave, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
            }
        }
    }
}
