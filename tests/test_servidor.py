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
        self.s.operar('usuario', dict(nombre='Ana Perez', dni='01234567', codigo='ANA'))
        for placa in ('ABC123', 'DEF456'):
            self.s.operar('vehiculo', dict(tipo='auto', placa=placa, marca='Toyota', modelo='Yaris', color='Azul'))

    def ingresar(self, placa='ABC123'):
        return self.s.operar('ingreso', dict(usuario='ANA', vehiculo=placa, espacio='A01'))

    def test_dni_invalido_y_duplicado(self):
        for dni in ('123456789012', 'ABCDEFGH', '01234567'):
            with self.assertRaises(ValueError):
                self.s.operar('usuario', dict(nombre='Luis Perez', dni=dni, codigo='LUIS'))
        self.assertEqual(len(self.s.usuarios), 1)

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
            self.s.operar('ingreso', dict(usuario='ANA', vehiculo='ABC123', espacio='M01'))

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
