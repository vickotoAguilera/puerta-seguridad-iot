package cl.inacap.accesoiot.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun IndicadorRed(enLinea: Boolean, pendientes: Int, modifier: Modifier = Modifier) {
    Row(modifier, verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.size(10.dp).clip(CircleShape).background(if (enLinea) Aprobado else Denegado))
        Spacer(Modifier.width(8.dp))
        Text(
            if (enLinea) "En línea" else "Sin conexión · $pendientes pendientes",
            color = TextoSuave, fontSize = 13.sp,
        )
        if (enLinea && pendientes > 0) Text(" · $pendientes pendientes", color = TextoSuave, fontSize = 13.sp)
    }
}
