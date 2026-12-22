package cl.inacap.accesoiot

import android.Manifest
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.compose.runtime.*
import cl.inacap.accesoiot.ui.AccesoTheme
import cl.inacap.accesoiot.ui.PantallaControlPuerta
import cl.inacap.accesoiot.ui.PantallaEscaner
import cl.inacap.accesoiot.ui.PantallaHistorial
import cl.inacap.accesoiot.ui.PantallaLogin
import cl.inacap.accesoiot.ui.PantallaPersonas
import cl.inacap.accesoiot.ui.PermisoCamara

class MainActivity : ComponentActivity() {
    private val vm: ScanViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            AccesoTheme {
                val pantalla by vm.pantalla.collectAsState()
                var permiso by remember { mutableStateOf(false) }
                val pedir = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { permiso = it }
                LaunchedEffect(Unit) { pedir.launch(Manifest.permission.CAMERA) }

                BackHandler(enabled = pantalla == Pantalla.Historial || pantalla == Pantalla.Puerta || pantalla == Pantalla.Personas) { vm.ir(Pantalla.Escaner) }

                when (pantalla) {
                    Pantalla.Login -> {
                        val cargando by vm.cargandoLogin.collectAsState()
                        val error by vm.errorLogin.collectAsState()
                        PantallaLogin(vm.urlServidor, cargando, error, vm::iniciarSesion)
                    }
                    Pantalla.Escaner -> if (permiso) PantallaEscaner(vm) else PermisoCamara { pedir.launch(Manifest.permission.CAMERA) }
                    Pantalla.Historial -> PantallaHistorial(vm) { vm.ir(Pantalla.Escaner) }
                    Pantalla.Puerta -> PantallaControlPuerta(vm) { vm.ir(Pantalla.Escaner) }
                    Pantalla.Personas -> PantallaPersonas(
                        vm = vm,
                        onVolver = { vm.ir(Pantalla.Escaner) },
                        onEnrolar = {
                            vm.ir(Pantalla.Escaner)
                            vm.abrirEnrolamiento()
                        },
                    )
                }
            }
        }
    }
}
