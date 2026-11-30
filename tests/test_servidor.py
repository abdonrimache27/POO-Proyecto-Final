import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen
from urllib.error import HTTPError
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from servidor import SistemaCompartido, crear_servidor


class PruebasWeb(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)
        self.ruta = Path(self.temporal.name) / 'datos.json'
        self.s = SistemaCompartido(self.ruta)
        for n, placa in enumerate(('ABC123', 'DEF456')):
            self.s.operar('registro', dict(nombre='Ana Perez' if n == 0 else 'Luis Perez', dni=f'{1234567+n:08}',
                tipo='auto', placa=placa, marca='Toyota'))

    def ingresar(self, placa='ABC123'):
        return self.s.operar('ingreso', dict(usuario='REG-0001' if placa == 'ABC123' else 'REG-0002', vehiculo=placa, espacio='A01'))

    def test_dni_invalido_y_duplicado(self):
        for dni in ('123456789012', 'ABCDEFGH', '01234567'):
            with self.assertRaises(ValueError):
                self.s.operar('registro', dict(nombre='Luis Perez', dni=dni, tipo='auto', placa='ZZZ999', marca='Marca', modelo='Modelo', color='Azul'))
        self.assertEqual(len(self.s.usuarios), 2)

    def test_competencia_por_plaza(self):
        barrera = threading.Barrier(2)
        def intentar(placa):
            barrera.wait()
            try:
                self.ingresar(placa)
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(2) as ejecutor:
            resultados = list(ejecutor.map(intentar, ['ABC123', 'DEF456']))
        self.assertEqual(sorted(resultados), [False, True])
        recuperado = SistemaCompartido(self.ruta)
        self.assertEqual(len(recuperado.estacionamiento.registros), 1)

    def test_fallo_disco_revierte_memoria_y_archivo(self):
        original = self.ruta.read_bytes()
        with patch.object(self.s.almacen, 'guardar', side_effect=OSError('Disco lleno')):
            with self.assertRaises(OSError):
                self.ingresar()
        self.assertEqual(len(self.s.estacionamiento.registros), 0)
        self.assertEqual(self.ruta.read_bytes(), original)

    def test_pago_unico_y_recuperacion(self):
        self.ingresar()
        c = self.s.operar('cotizar', {'codigo': 1})
        datos = dict(token=c['token'], medio='efectivo', recibido='10')
        self.s.operar('salida', datos)
        with self.assertRaises(ValueError):
            self.s.operar('salida', datos)
        nuevo = SistemaCompartido(self.ruta)
        self.assertEqual(len(nuevo.estacionamiento.pagos), 1)
        self.assertEqual(nuevo.estacionamiento.espacios[0].estado, 'disponible')

    def test_tipo_incompatible(self):
        with self.assertRaises(ValueError):
            self.s.operar('ingreso', dict(usuario='REG-0001', vehiculo='ABC123', espacio='M01'))

    def test_registro_atomico_codigo_y_propietario_persisten(self):
        self.assertEqual([u.codigo_usuario for u in self.s.usuarios], ['REG-0001', 'REG-0002'])
        with self.assertRaises(ValueError):
            self.s.operar('registro', dict(nombre='Otra Persona', dni='00000003',
                tipo='auto', placa='ABC-123', marca='Marca', modelo='Modelo', color='Azul'))
        self.assertEqual(len(self.s.usuarios), 2)
        nuevo = SistemaCompartido(self.ruta)
        self.assertIs(nuevo.vehiculos[0].propietario, nuevo.usuarios[0])
        self.assertEqual(nuevo.vehiculos[0].modelo, 'No especificado')
        self.assertEqual(nuevo.vehiculos[0].color, 'No especificado')
        nuevo.operar('registro', dict(nombre='Otra Persona', dni='00000003',
            tipo='auto', placa='GHI789', marca='Marca', modelo='Modelo', color='Azul'))
        self.assertEqual(nuevo.usuarios[-1].codigo_usuario, 'REG-0003')

    def test_rechaza_placa_ajena(self):
        with self.assertRaisesRegex(ValueError, 'no está vinculada'):
            self.s.operar('ingreso', dict(usuario='REG-0001', vehiculo='DEF456', espacio='A01'))
        self.assertEqual(len(self.s.estacionamiento.registros), 0)

    def test_usuario_dentro_no_puede_ingresar_otro_vehiculo(self):
        from vehiculo import Auto
        v = Auto('GHI789', 'Marca', 'Modelo', 'Azul')
        v.asignar_propietario(self.s.usuarios[0])
        self.s.vehiculos.append(v)
        self.ingresar()
        with self.assertRaisesRegex(ValueError, 'usuario ya está dentro'):
            self.s.operar('ingreso', dict(usuario='REG-0001', vehiculo='GHI789', espacio='A02'))
        self.assertEqual(self.s.estacionamiento.espacios[1].estado, 'disponible')

    def test_datos_anteriores_requieren_vinculacion_explicita(self):
        import json
        datos = json.loads(self.ruta.read_text(encoding='utf-8'))
        for v in datos['vehiculos']:
            del v['propietario']
        self.ruta.write_text(json.dumps(datos), encoding='utf-8')
        nuevo = SistemaCompartido(self.ruta)
        self.assertIsNone(nuevo.vehiculos[0].propietario)
        nuevo.operar('vincular', dict(usuario='REG-0001', vehiculo='ABC123'))
        recuperado = SistemaCompartido(self.ruta)
        self.assertIs(recuperado.vehiculos[0].propietario, recuperado.usuarios[0])

    def test_cotizacion_identifica_propietario_y_placa(self):
        self.ingresar()
        detalle = self.s.operar('cotizar', {'codigo': 1})['mensaje']
        self.assertIn('Ana Perez', detalle)
        self.assertIn('ABC123', detalle)

    def test_http_no_publica_json(self):
        servidor = crear_servidor('127.0.0.1', 0, self.ruta)
        hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        try:
            base = f'http://127.0.0.1:{servidor.server_port}'
            with urlopen(base + '/') as respuesta:
                self.assertIn(b'ESTACIONA', respuesta.read())
            with self.assertRaises(HTTPError) as error:
                urlopen(base + '/datos/estacionamiento.json')
            self.assertEqual(error.exception.code, 404)
        finally:
            servidor.shutdown()
            servidor.server_close()
            hilo.join()


if __name__ == '__main__':
    unittest.main()
