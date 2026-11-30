import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
from personas import Usuario, UsuarioOperador
from vehiculo import Vehiculo
from validaciones import entero_positivo, dni
from principal import ejecutar

class ValidacionesTests(unittest.TestCase):
    def test_mensajes_del_dni_segun_el_error(self):
        casos = [('', 'Ingrese el DNI'), ('   ', 'Ingrese el DNI'),
                 ('a', 'solo admite números'), ('1234abcd', 'solo admite números'),
                 ('12345678901a', 'solo admite números'),
                 ('1234567', 'incompleto'), ('123456789012', 'demasiados dígitos')]
        for valor, mensaje in casos:
            with self.subTest(valor=valor), self.assertRaisesRegex(ValueError, mensaje):
                dni(valor)

    def test_dni_invalido(self):
        for dni in ['123456789012', '1234567', 'abcdefgh', '1234abcd', '', ' 12345678', '12345678 ', '１２３４５６７８', 12345678]:
            with self.subTest(dni=dni), self.assertRaises(ValueError):
                Usuario('Ana Pérez', dni, 'U1')

    def test_dni_con_cero_y_solo_lectura(self):
        usuario = Usuario('Ana Pérez', '01234567', 'u1')
        self.assertEqual(usuario.documento, '01234567')
        with self.assertRaises(AttributeError):
            usuario.documento = '123456789012'

    def test_nombre_y_estado_anterior(self):
        usuario = Usuario('Ana Pérez', '01234567', 'U1')
        for nombre in ['Ana123', '', '   ', '!!!', 'Ana\nPérez']:
            with self.subTest(nombre=nombre), self.assertRaises(ValueError):
                usuario.nombre_completo = nombre
            self.assertEqual(usuario.nombre_completo, 'Ana Pérez')
        usuario.nombre_completo = "María del Pilar O'Connor"

    def test_codigos_invalidos(self):
        for codigo in ['', ' ', 'U 1', '<script>', '-U1', 'U1-']:
            with self.subTest(codigo=codigo), self.assertRaises(ValueError):
                Usuario('Ana Pérez', '01234567', codigo)

    def test_placas_normalizadas(self):
        a = Vehiculo('abc123', 'Marca', 'Modelo', 'azul', 'auto')
        b = Vehiculo('ABC123', 'Marca', 'Modelo', 'azul', 'auto')
        self.assertEqual(a.placa, b.placa)
        for placa in ['', 'ABC', 'ABC123456', 'ABC 123', 'ABC@@@', 'ABC-123']:
            with self.subTest(placa=placa), self.assertRaises(ValueError):
                Vehiculo(placa, 'Marca', 'Modelo', 'azul', 'auto')

    def test_campos_vehiculo_obligatorios(self):
        for valores in [('', 'Modelo', 'azul'), ('Marca', '', 'azul'), ('Marca', 'Modelo', '')]:
            with self.subTest(valores=valores), self.assertRaises(ValueError):
                Vehiculo('ABC123', *valores, 'auto')

    def test_numeros_y_limites(self):
        for valor in ['texto', '', '0', '-1', '1.5', '1441', '9'*100]:
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                entero_positivo(valor, 'Duración', 1440)
        self.assertEqual(entero_positivo('1', maximo=1440), 1)
        self.assertEqual(entero_positivo('1440', maximo=1440), 1440)

    def test_rol_doble(self):
        usuario = UsuarioOperador('Ana Pérez', '01234567', 'U1', 'O1')
        salida = StringIO()
        with redirect_stdout(salida):
            usuario.mostrar_informacion()
        self.assertIn('U1', salida.getvalue())
        self.assertIn('O1', salida.getvalue())
        usuario.autorizado = False
        self.assertFalse(usuario.autorizado)
        with self.assertRaises(ValueError):
            usuario.autorizado = 'sí'

    def test_menu_rechaza_dni_y_duplicados(self):
        entradas = ['1','U1','Ana Pérez','123456789012','texto','01234567',
                    '1','U2','Otra Persona','01234567','12345678',
                    '2','3','abc123','Marca','Modelo','azul',
                    '2','3','ABC123','DEF456','Marca','Modelo','rojo','0']
        salida = StringIO()
        with tempfile.TemporaryDirectory() as carpeta, patch('builtins.input', side_effect=entradas), redirect_stdout(salida):
            ejecutar(Path(carpeta) / 'datos.json')
        texto = salida.getvalue()
        self.assertEqual(texto.count('Usuario registrado'), 2)
        self.assertEqual(texto.count('Vehículo registrado'), 2)
        self.assertIn('El DNI ya está registrado', texto)
        self.assertIn('La placa ya está registrada', texto)
        self.assertIn('Sesión finalizada', texto)

if __name__ == '__main__':
    unittest.main()
