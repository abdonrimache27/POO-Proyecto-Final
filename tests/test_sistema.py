"""Verificaciones del proyecto: python -m unittest -v"""
import unittest
from datetime import datetime, timedelta
from personas import Persona, Usuario, Operador, UsuarioOperador
from vehiculo import Vehiculo
from estacionamiento import Estacionamiento


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 10, 25, 8)
        self.fin = self.now + timedelta(minutes=30)
        self.usuario = Usuario("Ana Demo", "00000001", "U1")
        self.car = Vehiculo("DEM-001", "M", "X", "azul", "auto")
        self.lot = Estacionamiento("Demo")
        self.espacio = self.lot.agregar_espacio("A1", "A", "auto")
        self.lot.agregar_espacio("A2", "A", "auto")

    def test_abstract_contract(self):
        with self.assertRaises(TypeError):
            Persona("Ana", "00000001")

    def test_setters_preserve_valid_state(self):
        with self.assertRaises(ValueError):
            self.usuario.nombre_completo = " "
        with self.assertRaises(ValueError):
            self.usuario.autorizado = "sí"
        with self.assertRaises(ValueError):
            self.car.tipo = "bus"
        self.assertEqual(self.usuario.nombre_completo, "Ana Demo")
        self.assertTrue(self.usuario.autorizado)
        self.assertEqual(self.car.tipo, "auto")

    def test_diamond(self):
        dual = UsuarioOperador("Alex", "00000001", "U2", "O2")
        self.assertIsInstance(dual, Usuario)
        self.assertIsInstance(dual, Operador)
        self.assertEqual(UsuarioOperador.__mro__[:4],
                         (UsuarioOperador, Usuario, Operador, Persona))

    def test_entry_exit(self):
        record = self.lot.registrar_ingreso(self.usuario, self.car,
                                   "A1", self.now)
        self.assertEqual(self.espacio.estado, "ocupado")
        self.assertEqual(self.lot.registrar_salida(record.codigo, self.fin), 30)
        self.assertEqual(self.espacio.estado, "disponible")
        with self.assertRaises(ValueError):
            self.lot.registrar_salida(record.codigo, self.fin)

    def test_invalid_exit_does_not_release_space(self):
        record = self.lot.registrar_ingreso(self.usuario, self.car,
                                   "A1", self.now)
        with self.assertRaises(ValueError):
            self.lot.registrar_salida(record.codigo,
                               self.now - timedelta(minutes=1))
        self.assertEqual(self.espacio.estado, "ocupado")
        self.assertIsNone(record.salida)

    def test_access_and_duplicate_entry(self):
        self.usuario.autorizado = False
        with self.assertRaises(ValueError):
            self.lot.registrar_ingreso(self.usuario, self.car, "A1", self.now)
        self.usuario.autorizado = True
        self.lot.registrar_ingreso(self.usuario, self.car, "A1", self.now)
        with self.assertRaises(ValueError):
            self.lot.registrar_ingreso(self.usuario, self.car, "A2", self.now)

    def test_reserved_space_and_vehicle(self):
        booking = self.lot.reservar(self.usuario, self.car,
                                   "A1", self.now, self.fin)
        other = Usuario("Otra persona", "00000002", "U2")
        with self.assertRaises(ValueError):
            self.lot.registrar_ingreso(other, self.car, "A1", self.now)
        with self.assertRaises(ValueError):
            self.lot.registrar_ingreso(self.usuario, self.car, "A2", self.now)
        self.lot.registrar_ingreso(self.usuario, self.car, "A1", self.now)
        self.assertEqual(booking.estado, "utilizada")

    def test_expiration_boundary(self):
        booking = self.lot.reservar(self.usuario, self.car,
                                   "A1", self.now, self.fin)
        self.assertFalse(booking.es_valida(self.fin))
        self.assertEqual(self.lot.contar_disponibles(self.fin), 2)
        self.assertEqual(booking.estado, "vencida")

    def test_cancellation(self):
        booking = self.lot.reservar(self.usuario, self.car,
                                   "A1", self.now, self.fin)
        self.lot.cancelar_reserva(booking.codigo)
        self.assertEqual(self.espacio.estado, "disponible")
        self.assertEqual(booking.estado, "cancelada")

    def test_incompatible_and_duplicate_space(self):
        self.car.tipo = "moto"
        with self.assertRaises(ValueError):
            self.lot.registrar_ingreso(self.usuario, self.car, "A1", self.now)
        with self.assertRaises(ValueError):
            self.lot.agregar_espacio("A1", "B", "auto")

    def test_invalid_interval_and_general_incident(self):
        with self.assertRaises(ValueError):
            self.lot.reservar(self.usuario, self.car,
                             "A1", self.now, self.now)
        self.assertEqual(self.espacio.estado, "disponible")
        event = self.lot.registrar_incidencia(self.now, "general",
                                         "Señal deteriorada")
        self.assertIsNone(event.usuario)
        self.assertIn("Señal deteriorada", event.detalle())


if __name__ == "__main__":
    unittest.main()
