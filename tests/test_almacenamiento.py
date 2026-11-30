import json
import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch
from almacenamiento import Almacenamiento
from estacionamiento import Estacionamiento
from personas import Usuario
from vehiculo import Auto, Motocicleta


class AlmacenamientoTests(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.ruta = Path(self.temporal.name) / 'datos' / 'estacionamiento.json'
        self.almacen = Almacenamiento(self.ruta)
        self.usuario = Usuario('Ana Pérez', '01234567', 'U1')
        self.otro_usuario = Usuario('Luis Perez', '01234568', 'U2')
        self.auto = Auto('ABC123', 'Marca', 'Modelo', 'Azul')
        self.moto = Motocicleta('MOT123', 'Honda', 'Modelo', 'Rojo')
        self.e = Estacionamiento('Prueba')
        self.e.agregar_espacio('A01', 'Autos', 'auto')
        self.e.agregar_espacio('M01', 'Motos', 'motocicleta')

    def tearDown(self):
        self.temporal.cleanup()

    def guardar(self):
        self.almacen.guardar(self.e, [self.usuario, self.otro_usuario], [self.auto, self.moto])

    def test_reabrir_recupera_datos_referencias_tarifa_y_cobro(self):
        ahora = datetime.now()
        r = self.e.registrar_ingreso(self.usuario, self.auto, 'A01', ahora)
        self.e.tarifario.actualizar('auto', '9')
        self.e.reservar(self.otro_usuario, self.moto, 'M01', ahora, ahora+timedelta(minutes=10))
        self.e.registrar_incidencia(ahora, 'Observación', 'Descripción', self.usuario, self.auto, 'A01')
        self.usuario.autorizado = False
        self.guardar()
        e, usuarios, vehiculos = self.almacen.cargar()
        self.assertEqual(usuarios[0].documento, '01234567')
        self.assertFalse(usuarios[0].autorizado)
        self.assertIs(e.registros[0].usuario, usuarios[0])
        self.assertIs(e.registros[0].vehiculo, vehiculos[0])
        self.assertEqual(e.espacios[0].estado, 'ocupado')
        self.assertEqual(e.espacios[1].estado, 'reservado')
        self.assertEqual(e.incidencias[0].descripcion, 'Descripción')
        c = e.cotizar_salida(r.codigo, ahora+timedelta(minutes=30))
        self.assertEqual(c.total, 5)
        pago = e.cobrar_salida(c, 'efectivo', '10')
        self.almacen.guardar(e, usuarios, vehiculos)
        e, _, _ = self.almacen.cargar()
        self.assertEqual(e.pagos[0].comprobante(), pago.comprobante())
        self.assertEqual(e.espacios[0].estado, 'disponible')
        self.assertIsNotNone(e.registros[0].salida)

    def test_archivo_inexistente_y_archivo_danado(self):
        self.assertIsNone(self.almacen.cargar())
        self.ruta.parent.mkdir()
        self.ruta.write_text('{incompleto', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'se conserva sin cambios'):
            self.almacen.cargar()
        self.assertEqual(self.ruta.read_text(), '{incompleto')

    def test_error_de_escritura_conserva_archivo_anterior(self):
        self.guardar()
        original = self.ruta.read_bytes()
        self.usuario.nombre_completo = 'Otro Nombre'
        with patch('almacenamiento.os.replace', side_effect=OSError('Sin espacio')):
            with self.assertRaises(OSError):
                self.guardar()
        self.assertEqual(self.ruta.read_bytes(), original)
        self.assertEqual(list(self.ruta.parent.glob('*.tmp')), [])

    def test_duplicados_no_sobrescriben_archivo(self):
        self.guardar()
        datos = json.loads(self.ruta.read_text(encoding='utf-8'))
        datos['usuarios'].append(datos['usuarios'][0])
        self.ruta.write_text(json.dumps(datos), encoding='utf-8')
        original = self.ruta.read_bytes()
        from errores import ArchivoDatosInvalido
        with self.assertRaises(ArchivoDatosInvalido) as contexto:
            self.almacen.cargar()
        self.assertIsNotNone(contexto.exception.__cause__)
        self.assertEqual(self.ruta.read_bytes(), original)

    def test_cuatro_tipos_conservan_clase_y_atributos(self):
        from vehiculo import Vehiculo, Auto, Motocicleta, Mototaxi, Camioneta
        for clase in (Auto, Motocicleta, Mototaxi, Camioneta):
            original = clase('XYZ123', 'Marca', 'Modelo', 'Azul')
            copia = Vehiculo.desde_diccionario(original.a_diccionario())
            self.assertIs(type(copia), clase)
            self.assertEqual(copia.a_diccionario(), original.a_diccionario())

    def test_consola_guarda_y_recupera_usuario(self):
        from principal import ejecutar
        from contextlib import redirect_stdout
        from io import StringIO
        entradas = ['1', 'U1', 'Ana Pérez', '01234567', '0']
        with patch('builtins.input', side_effect=entradas), redirect_stdout(StringIO()):
            ejecutar(self.ruta)
        salida = StringIO()
        with patch('builtins.input', side_effect=['10', '0']), redirect_stdout(salida):
            ejecutar(self.ruta)
        self.assertIn('Ana Pérez', salida.getvalue())
        e, usuarios, vehiculos = self.almacen.cargar()
        self.assertEqual(len(usuarios), 1)
        self.assertEqual(len(e.espacios), 20)

    def test_errores_de_dominio(self):
        from errores import VehiculoYaIngresado, EspacioNoDisponible
        ahora = datetime.now()
        self.e.registrar_ingreso(self.usuario, self.auto, 'A01', ahora)
        with self.assertRaises(VehiculoYaIngresado):
            self.e.registrar_ingreso(self.usuario, self.auto, 'A01', ahora)
        otro = Auto('DEF456', 'Marca', 'Modelo', 'Gris')
        with self.assertRaises(EspacioNoDisponible):
            self.e.registrar_ingreso(self.otro_usuario, otro, 'A01', ahora)
