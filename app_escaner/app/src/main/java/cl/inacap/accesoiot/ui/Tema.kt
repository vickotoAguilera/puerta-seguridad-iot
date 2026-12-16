package cl.inacap.accesoiot.ui

import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.graphics.Color

val Fondo = Color(0xFF0B1020)
val Superficie = Color(0xFF151C33)
val Primario = Color(0xFF4F8CFF)
val Aprobado = Color(0xFF22C55E)
val Denegado = Color(0xFFEF4444)
val TextoSuave = Color(0xFF9AA5C4)

@Composable
fun AccesoTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = Primario,
            background = Fondo,
            surface = Superficie,
            onBackground = Color.White,
            onSurface = Color.White,
        ),
    ) {
        // Sin un Surface raíz, el Text sin color explícito saldría negro sobre el fondo oscuro.
        CompositionLocalProvider(LocalContentColor provides Color.White, content = content)
    }
}
