"""Pruebas de los formularios reales, sin interacción manual."""
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
try:
    import tkinter as tk
    from interfaz import Aplicacion
except ImportError:
    tk = None


@unittest.skipIf(tk is None, 'Tkinter no está instalado')
class InterfazTests(unittest.TestCase):
    def setUp(self):
        try:
            self.raiz = tk.Tk()
        except tk.TclError:
            self.skipTest('No hay una pantalla disponible para Tkinter')
        self.raiz.withdraw()
        self.temporal = tempfile.TemporaryDirectory()
        self.app = Aplicacion(self.raiz, Path(self.temporal.name) / 'datos.json')
        self.raiz.update_idletasks()
        self.documentos = []
        self.app.documento = lambda *args: self.documentos.append(args)

    def tearDown(self):
        if hasattr(self, 'app'):
            self.raiz.update_idletasks()
            self.raiz.after_cancel(self.app.reloj)
            self.raiz.destroy()
            self.temporal.cleanup()

    def completar(self, formulario, valores):
        formulario.ventana.withdraw()
        for campo, valor in valores.items():
            entrada = formulario.entradas[campo]
            if entrada.winfo_class() == 'TCombobox':
                entrada.set(valor)
            else:
                entrada.delete(0, 'end')
                entrada.insert(0, valor)

    def confirmar(self, formulario):
        # El botón invoca el mismo flujo que se utiliza en producción.
        for hijo in formulario.ventana.winfo_children():
            for boton in hijo.winfo_children():
                if boton.winfo_class() == 'TButton' and boton.cget('text') == 'Confirmar':
                    boton.invoke()
                    return
        self.fail('No se encontró el botón Confirmar')

    def usuario(self):
        f = self.app.nuevo_usuario()
        self.completar(f, {'Nombre completo': 'Ana Pérez', 'DNI': '01234567', 'Tipo': 'Auto', 'Placa': 'ABC123', 'Marca': 'Toyota'})
        self.assertNotIn('Modelo', f.entradas)
        self.assertNotIn('Color', f.entradas)
        self.confirmar(f)

    def ingreso(self, reserva=False):
        f = self.app.nuevo_movimiento(reserva)
        datos = {'Espacio': 'A01 · auto · disponible'}
        if reserva:
            datos['Duración en minutos'] = '10'
        self.completar(f, datos)
        self.confirmar(f)

    def test_dni_con_letras_preserva_formulario_y_admite_correccion(self):
        f = self.app.nuevo_usuario()
        self.completar(f, {'Nombre completo': 'Ana Pérez', 'DNI': 'abc', 'Tipo': 'Auto', 'Placa': 'ABC123', 'Marca': 'Toyota'})
        self.confirmar(f)
        self.assertIn('solo admite números', f.error.cget('text'))
        self.assertEqual(f.entradas['Nombre completo'].get(), 'Ana Pérez')
        self.assertEqual(len(self.app.usuarios), 0)
        self.completar(f, {'DNI': '01234567'})
        self.confirmar(f)
        self.assertEqual(self.app.usuarios[0].documento, '01234567')

    def test_ingreso_cobro_insuficiente_y_pago_libera_espacio(self):
        self.usuario()
        self.ingreso()
        self.assertIn('TICKET DE INGRESO', self.documentos[-1][1])
        self.app.seccion = 'Ingresos y salidas'
        self.app.refrescar()
        self.app.tabla_actual.selection_set('1')
        f = self.app.salida()
        self.completar(f, {'Efectivo recibido S/': '1'})
        self.confirmar(f)
        self.assertIn('no cubre', f.error.cget('text'))
        self.assertEqual(self.app.estacionamiento.espacios[0].estado, 'ocupado')
        self.completar(f, {'Efectivo recibido S/': '10'})
        with patch('interfaz.messagebox.askyesno', return_value=True):
            self.confirmar(f)
        self.assertEqual(self.app.estacionamiento.espacios[0].estado, 'disponible')
        self.assertEqual(self.app.estacionamiento.pagos[0].vuelto, 5)
        self.assertIn('COMPROBANTE INTERNO', self.documentos[-1][1])

    def test_reserva_y_cancelacion(self):
        self.usuario()
        self.ingreso(True)
        self.app.seccion = 'Reservas'
        self.app.refrescar()
        self.app.tabla_actual.selection_set('1')
        with patch('interfaz.messagebox.askyesno', return_value=True):
            self.app.cancelar_reserva()
        self.assertEqual(self.app.estacionamiento.reservas[0].estado, 'cancelada')
        self.assertEqual(self.app.estacionamiento.espacios[0].estado, 'disponible')

    def test_todas_las_secciones_se_pueden_construir(self):
        for seccion in self.app.SECCIONES:
            with self.subTest(seccion=seccion):
                self.app.seccion = seccion
                self.app.refrescar()
                self.raiz.update_idletasks()

    def test_espacios_filtrados_al_cambiar_vehiculo(self):
        from vehiculo import Motocicleta
        self.usuario()
        moto = Motocicleta('MOT123', 'Honda', 'Modelo', 'Rojo')
        moto.asignar_propietario(self.app.usuarios[0])
        self.app.vehiculos.append(moto)
        f = self.app.nuevo_movimiento()
        f.ventana.withdraw()
        f.entradas['Vehículo'].set('MOT123 · motocicleta')
        f.entradas['Vehículo'].event_generate('<<ComboboxSelected>>')
        self.raiz.update()
        opciones = f.entradas['Espacio'].cget('values')
        self.assertEqual(len(opciones), 5)
        self.assertTrue(all(str(o).startswith('M0') for o in opciones))
        self.assertTrue(f.entradas['Espacio'].get().startswith('M01'))
        self.confirmar(f)
        self.assertEqual(self.app.estacionamiento.registros[0].espacio.numero, 'M01')

    def test_usuario_selecciona_su_placa_y_avisa_si_esta_dentro(self):
        from registro import registrar
        self.usuario()
        registrar(self.app.usuarios, self.app.vehiculos, dict(nombre='Luis Perez', dni='00000002',
                  placa='MOT123', tipo='motocicleta', marca='Honda', modelo='Modelo', color='Rojo'))
        f = self.app.nuevo_movimiento()
        f.ventana.withdraw()
        self.assertEqual(f.entradas['Vehículo'].get(), 'ABC123 · auto')
        f.entradas['Usuario'].current(1)
        f.entradas['Usuario'].event_generate('<<ComboboxSelected>>')
        self.raiz.update()
        self.assertEqual(f.entradas['Vehículo'].get(), 'MOT123 · motocicleta')
        self.assertEqual(len(f.entradas['Vehículo'].cget('values')), 1)
        self.confirmar(f)
        f = self.app.nuevo_movimiento()
        f.ventana.withdraw()
        f.entradas['Usuario'].current(1)
        f.entradas['Usuario'].event_generate('<<ComboboxSelected>>')
        self.raiz.update()
        self.assertIn('ya está dentro', f.error.cget('text'))
        self.assertEqual(f.entradas['Espacio'].get(), '')

    def test_no_ofrece_ocupados_y_respeta_reserva_propia(self):
        from personas import Usuario
        from datetime import datetime, timedelta
        self.usuario()
        u, v = self.app.usuarios[0], self.app.vehiculos[0]
        ahora = datetime.now()
        self.app.estacionamiento.reservar(u, v, 'A02', ahora, ahora+timedelta(minutes=10))
        self.assertEqual([e.numero for e in self.app.espacios_para(u, v)], ['A02'])
        self.assertEqual(self.app.espacios_para(u, v, True), [])
        otro = Usuario('Otra Persona', '12345678', 'U2')
        self.assertEqual(self.app.espacios_para(otro, v), [])
        self.app.estacionamiento.registrar_ingreso(u, v, 'A02', datetime.now())
        self.assertEqual(self.app.espacios_para(u, v), [])

    def test_sin_cupos_no_confirma_ingreso(self):
        from vehiculo import Auto
        from personas import Usuario
        from datetime import datetime
        self.usuario()
        for n in range(1, 6):
            v = Auto(f'AAA{n:03}', 'Marca', 'Modelo', 'Azul')
            u = Usuario('Otro Usuario', f'{n:08}', f'OTRO{n}')
            self.app.estacionamiento.registrar_ingreso(u, v, f'A{n:02}', datetime.now())
        f = self.app.nuevo_movimiento()
        f.ventana.withdraw()
        self.assertEqual(f.entradas['Espacio'].get(), '')
        self.assertIn('No hay espacios', f.error.cget('text'))
        self.confirmar(f)
        self.assertEqual(len(self.app.estacionamiento.registros), 5)


if __name__ == '__main__':
    unittest.main()
