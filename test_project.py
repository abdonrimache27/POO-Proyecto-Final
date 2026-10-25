"""Verificaciones del proyecto: python -m unittest -v"""
import unittest
from datetime import datetime, timedelta
from people import Person, User, Operator, UserOperator
from vehicle import Vehicle
from parking import ParkingLot


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 10, 25, 8)
        self.end = self.now + timedelta(minutes=30)
        self.user = User("Ana Demo", "DEMO", "U1")
        self.car = Vehicle("DEM-001", "M", "X", "azul", "auto")
        self.lot = ParkingLot("Demo")
        self.space = self.lot.add_space("A1", "A", "auto")
        self.lot.add_space("A2", "A", "auto")

    def test_abstract_contract(self):
        with self.assertRaises(TypeError):
            Person("Ana", "DEMO")

    def test_setters_preserve_valid_state(self):
        with self.assertRaises(ValueError):
            self.user.full_name = " "
        with self.assertRaises(ValueError):
            self.user.authorized = "sí"
        with self.assertRaises(ValueError):
            self.car.kind = "bus"
        self.assertEqual(self.user.full_name, "Ana Demo")
        self.assertTrue(self.user.authorized)
        self.assertEqual(self.car.kind, "auto")

    def test_diamond(self):
        dual = UserOperator("Alex", "DEMO", "U2", "O2")
        self.assertIsInstance(dual, User)
        self.assertIsInstance(dual, Operator)
        self.assertEqual(UserOperator.__mro__[:4],
                         (UserOperator, User, Operator, Person))

    def test_entry_exit(self):
        record = self.lot.check_in(self.user, self.car,
                                   "A1", self.now)
        self.assertEqual(self.space.state, "occupied")
        self.assertEqual(self.lot.check_out(record.code, self.end), 30)
        self.assertEqual(self.space.state, "available")
        with self.assertRaises(ValueError):
            self.lot.check_out(record.code, self.end)

    def test_invalid_exit_does_not_release_space(self):
        record = self.lot.check_in(self.user, self.car,
                                   "A1", self.now)
        with self.assertRaises(ValueError):
            self.lot.check_out(record.code,
                               self.now - timedelta(minutes=1))
        self.assertEqual(self.space.state, "occupied")
        self.assertIsNone(record.exited_at)

    def test_access_and_duplicate_entry(self):
        self.user.authorized = False
        with self.assertRaises(ValueError):
            self.lot.check_in(self.user, self.car, "A1", self.now)
        self.user.authorized = True
        self.lot.check_in(self.user, self.car, "A1", self.now)
        with self.assertRaises(ValueError):
            self.lot.check_in(self.user, self.car, "A2", self.now)

    def test_reserved_space_and_vehicle(self):
        booking = self.lot.reserve(self.user, self.car,
                                   "A1", self.now, self.end)
        other = User("Otra persona", "DEMO2", "U2")
        with self.assertRaises(ValueError):
            self.lot.check_in(other, self.car, "A1", self.now)
        with self.assertRaises(ValueError):
            self.lot.check_in(self.user, self.car, "A2", self.now)
        self.lot.check_in(self.user, self.car, "A1", self.now)
        self.assertEqual(booking.status, "used")

    def test_expiration_boundary(self):
        booking = self.lot.reserve(self.user, self.car,
                                   "A1", self.now, self.end)
        self.assertFalse(booking.is_valid(self.end))
        self.assertEqual(self.lot.available_count(self.end), 2)
        self.assertEqual(booking.status, "expired")

    def test_cancellation(self):
        booking = self.lot.reserve(self.user, self.car,
                                   "A1", self.now, self.end)
        self.lot.cancel_reservation(booking.code)
        self.assertEqual(self.space.state, "available")
        self.assertEqual(booking.status, "cancelled")

    def test_incompatible_and_duplicate_space(self):
        self.car.kind = "moto"
        with self.assertRaises(ValueError):
            self.lot.check_in(self.user, self.car, "A1", self.now)
        with self.assertRaises(ValueError):
            self.lot.add_space("A1", "B", "auto")

    def test_invalid_interval_and_general_incident(self):
        with self.assertRaises(ValueError):
            self.lot.reserve(self.user, self.car,
                             "A1", self.now, self.now)
        self.assertEqual(self.space.state, "available")
        event = self.lot.report_incident(self.now, "general",
                                         "Señal deteriorada")
        self.assertIsNone(event.user)
        self.assertIn("Señal deteriorada", event.detail())


if __name__ == "__main__":
    unittest.main()
