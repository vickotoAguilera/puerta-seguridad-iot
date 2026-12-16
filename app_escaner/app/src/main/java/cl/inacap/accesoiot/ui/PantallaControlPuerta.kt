package cl.inacap.accesoiot.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import cl.inacap.accesoiot.ScanViewModel

@Composable
fun PantallaControlPuerta(vm: ScanViewModel, onVolver: () -> Unit) {
    val estado by vm.puertaEstado.collectAsState()
    val cargando by vm.puertaCargando.collectAsState()
    val conectado by vm.serial.conectado.collectAsState()
    val mensaje by vm.serial.mensaje.collectAsState()
    val consola by vm.consola.collectAsState()
    val lista = rememberLazyListState()
    LaunchedEffect(consola.size) { if (consola.isNotEmpty()) lista.scrollToItem(consola.lastIndex) }

    Column(
        Modifier.fillMaxSize().background(Fondo).statusBarsPadding().navigationBarsPadding()
            .verticalScroll(rememberScrollState()).padding(horizontal = 20.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Row(Modifier.padding(top = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onVolver) { Icon(Icons.AutoMirrored.Filled.ArrowBack, "Volver") }
            Text("Control de puerta", fontSize = 22.sp, fontWeight = FontWeight.Bold)
        }

        Tarjeta("Por WiFi (servidor)") {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button({ vm.ordenWifi("abrir") }, enabled = !cargando, modifier = Modifier.weight(1f)) { Text("Abrir") }
                Button({ vm.ordenWifi("denegar") }, enabled = !cargando, modifier = Modifier.weight(1f)) { Text("Denegar") }
                OutlinedButton({ vm.ordenWifi("estado") }, enabled = !cargando, modifier = Modifier.weight(1f)) { Text("Estado") }
            }
            if (cargando) LinearProgressIndicator(Modifier.fillMaxWidth())
            estado?.let { Text(it, color = TextoSuave, fontSize = 14.sp) }
        }

        Tarjeta("Por cable USB (serial)") {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(vm::conectarSerial, enabled = !conectado, modifier = Modifier.weight(1f)) { Text("Conectar") }
                OutlinedButton(vm::desconectarSerial, enabled = conectado, modifier = Modifier.weight(1f)) { Text("Desconectar") }
            }
            mensaje?.let { Text(it, color = TextoSuave, fontSize = 13.sp) }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf('A' to "A Abrir", 'D' to "D Denegar", 'C' to "C Cerrar", 'E' to "E Estado").forEach { (c, t) ->
                    Button({ vm.ordenSerial(c) }, enabled = conectado, contentPadding = PaddingValues(horizontal = 4.dp), modifier = Modifier.weight(1f)) {
                        Text(t, fontSize = 12.sp, maxLines = 1)
                    }
                }
            }
            Surface(shape = RoundedCornerShape(12.dp), color = Fondo, modifier = Modifier.fillMaxWidth().height(200.dp)) {
                if (consola.isEmpty()) {
                    Text("Consola vacía", color = TextoSuave, fontSize = 12.sp, modifier = Modifier.padding(10.dp))
                } else {
                    LazyColumn(state = lista, modifier = Modifier.padding(10.dp)) {
                        items(consola) { Text(it, fontFamily = FontFamily.Monospace, fontSize = 12.sp) }
                    }
                }
            }
        }
        Spacer(Modifier.height(16.dp))
    }
}

@Composable
private fun Tarjeta(titulo: String, contenido: @Composable ColumnScope.() -> Unit) {
    Surface(shape = RoundedCornerShape(20.dp), color = Superficie, modifier = Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text(titulo, fontWeight = FontWeight.Bold, fontSize = 17.sp)
            contenido()
        }
    }
}
