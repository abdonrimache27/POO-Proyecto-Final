import tempfile
from pathlib import Path
import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import patch
from io import StringIO
from contextlib import redirect_stdout
from estacionamiento import Estacionamiento
from personas import Usuario
from vehiculo import Vehiculo, Motocicleta, Mototaxi, Auto, Camioneta
from principal import ejecutar

class CobrosTests(unittest.TestCase):
    def setUp(self):
        self.lote = Estacionamiento('Prueba')
        self.lote.agregar_espacio('A1', 'A', 'auto')
        self.usuario = Usuario('Ana Pérez', '01234567', 'U1')
        self.ahora = datetime(2026, 11, 16, 8)
        self.registro = self.lote.registrar_ingreso(
            self.usuario, Auto('ABC123', 'Marca', 'Modelo', 'azul'), 'A1', self.ahora)

    def test_subclases_y_tarifas(self):
        for clase, tipo, monto in [(Motocicleta,'motocicleta','2.00'),
                                   (Mototaxi,'mototaxi','3.00'),
                                   (Auto,'auto','5.00'), (Camioneta,'camioneta','7.00')]:
            with self.subTest(tipo=tipo):
                vehiculo = clase('ABC123','Marca','Modelo','azul')
                self.assertIsInstance(vehiculo, Vehiculo)
                self.assertEqual(vehiculo.tipo, tipo)
                self.assertEqual(self.lote.tarifario.tarifa(tipo), Decimal(monto))
                with self.assertRaises(ValueError):
                    vehiculo.tipo = 'bus'

    def test_limites_hora_iniciada(self):
        for tiempo, horas in [(timedelta(0),1),(timedelta(hours=1),1),
                              (timedelta(hours=1,microseconds=1),2),
                              (timedelta(hours=25),25)]:
            with self.subTest(tiempo=tiempo):
                c = self.lote.cotizar_salida(1,self.ahora+tiempo)
                self.assertEqual(c.horas,horas)
                self.assertEqual(c.total,Decimal('5')*horas)
        with self.assertRaises(ValueError):
            self.lote.cotizar_salida(1,self.ahora-timedelta(seconds=1))

    def test_ticket_y_tarifa_conservada(self):
        self.lote.tarifario.actualizar('auto','9')
        self.assertEqual(self.lote.cotizar_salida(1,self.ahora).total,Decimal('5'))
        self.assertIn('08:00:00', self.lote.ticket_ingreso(self.registro))
        self.assertIn('S/ 5.00', self.lote.ticket_ingreso(self.registro))

    def test_efectivo_vuelto_y_doble_cobro(self):
        c = self.lote.cotizar_salida(1,self.ahora+timedelta(minutes=61))
        with self.assertRaises(ValueError):self.lote.cobrar_salida(c,'efectivo','9')
        self.assertIsNone(self.registro.salida)
        self.assertEqual(self.registro.espacio.estado,'ocupado')
        pago = self.lote.cobrar_salida(c,'efectivo','20')
        self.assertEqual(pago.vuelto,Decimal('10.00'))
        self.assertEqual(self.registro.espacio.estado,'disponible')
        self.assertIn('COMPROBANTE INTERNO',pago.comprobante())
        with self.assertRaises(ValueError):self.lote.cobrar_salida(c,'efectivo','20')
        self.assertEqual(len(self.lote.pagos),1)

    def test_pagos_electronicos(self):
        for medio in ['yape','plin','bipay','tarjeta de crédito','tarjeta de débito']:
            with self.subTest(medio=medio):
                self.setUp()
                c = self.lote.cotizar_salida(1,self.ahora)
                with self.assertRaises(ValueError):self.lote.cobrar_salida(c,medio,referencia=' ')
                self.assertIsNone(self.registro.salida)
                pago = self.lote.cobrar_salida(c,medio,referencia='OP123')
                self.assertEqual(pago.referencia,'OP123')
                self.assertIn(medio,pago.comprobante())

    def test_importes_invalidos(self):
        c=self.lote.cotizar_salida(1,self.ahora)
        for monto in ['nan','Infinity','-2','texto','1.234']:
            with self.subTest(monto=monto),self.assertRaises(ValueError):
                self.lote.cobrar_salida(c,'efectivo',monto)
        self.assertIsNone(self.registro.salida)

    def test_menu_dni_ticket_y_cobro(self):
        entradas=['1','U1','Ana Pérez','123456789012','letras','01234567',
                  '2','3','ABC123','Marca','Modelo','azul',
                  '4','U1','ABC123','A01','5','1','1','0','20','s','13','0']
        salida=StringIO()
        with tempfile.TemporaryDirectory() as carpeta, patch('builtins.input',side_effect=entradas),redirect_stdout(salida):
            ejecutar(Path(carpeta) / 'datos.json')
        self.assertIn('TICKET DE INGRESO',salida.getvalue())
        self.assertIn('COMPROBANTE INTERNO',salida.getvalue())
        self.assertIn('TOTAL A PAGAR: S/ 5.00',salida.getvalue())

    def test_cancelacion_cobro(self):
        entradas=['1','U1','Ana Pérez','01234567','2','3','ABC123','Marca','Modelo','azul',
                  '4','U1','ABC123','A01','5','1','1','20','n','9','0']
        salida=StringIO()
        with tempfile.TemporaryDirectory() as carpeta, patch('builtins.input',side_effect=entradas),redirect_stdout(salida):
            ejecutar(Path(carpeta) / 'datos.json')
        self.assertIn('El vehículo continúa dentro',salida.getvalue())
        self.assertNotIn('COMPROBANTE INTERNO',salida.getvalue())

if __name__=='__main__':unittest.main()
