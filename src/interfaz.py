"""Interfaz gráfica del sistema de estacionamiento. Ejecutar este archivo."""
from datetime import datetime, timedelta
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from diseno import dibujar, TEXTO, GRIS, FONDO
from registro import registrar
from vehiculo import Motocicleta, Mototaxi, Auto, Camioneta
from cobros import Pago, importe
from validaciones import codigo, nombre, dni, placa, texto, entero_positivo
from almacenamiento import Almacenamiento


class ErrorCampo(ValueError):
    def __init__(self, campo, mensaje):
        super().__init__(mensaje)
        self.campo = campo


class Formulario:
    """Mantiene los datos del formulario cuando una validación falla."""
    def __init__(self, aplicacion, titulo, campos, guardar, nota=''):
        self.aplicacion = aplicacion
        self.ventana = tk.Toplevel(aplicacion.raiz)
        self.ventana.title(titulo)
        self.ventana.geometry(f'550x{min(760, 210+len(campos)*76)}')
        self.ventana.resizable(False, False)
        self.ventana.configure(bg='white')
        self.ventana.transient(aplicacion.raiz)
        self.ventana.grab_set()
        self.entradas = {}
        tk.Label(self.ventana, text=titulo, font=('Segoe UI', 20, 'bold'),
                 fg=TEXTO, bg='white').pack(anchor='w', padx=28, pady=(22, 4))
        if nota:
            tk.Label(self.ventana, text=nota, wraplength=490, justify='left',
                     fg=GRIS, bg='white', font=('Segoe UI', 10)).pack(anchor='w', padx=28)
        for etiqueta, opciones in campos:
            tk.Label(self.ventana, text=etiqueta, bg='white', fg=TEXTO,
                     font=('Segoe UI', 10)).pack(anchor='w', padx=28, pady=(12, 4))
            if opciones is None:
                entrada = ttk.Entry(self.ventana, font=('Segoe UI', 11))
            else:
                entrada = ttk.Combobox(self.ventana, values=opciones,
                                       state='readonly', font=('Segoe UI', 11))
                if opciones:
                    entrada.current(0)
            entrada.pack(fill='x', padx=28, ipady=4)
            self.entradas[etiqueta] = entrada
        self.error = tk.Label(self.ventana, text='', fg='#B54141', bg='white',
                              wraplength=490, justify='left', font=('Segoe UI', 10))
        self.error.pack(anchor='w', padx=28, pady=12)
        botones = tk.Frame(self.ventana, bg='white')
        botones.pack(fill='x', padx=28, pady=(0, 15))
        ttk.Button(botones, text='Cancelar', command=self.ventana.destroy).pack(side='left')
        ttk.Button(botones, text='Confirmar', style='Accion.TButton',
                   command=lambda: self.confirmar(guardar)).pack(side='right')
        if campos:
            self.entradas[campos[0][0]].focus_set()

    def valor(self, campo, validar=lambda v: v):
        try:
            return validar(self.entradas[campo].get())
        except ValueError as error:
            raise ErrorCampo(campo, str(error)) from None

    def confirmar(self, guardar):
        try:
            resultado = guardar(self)
        except ValueError as error:
            self.error.configure(text=str(error))
            if isinstance(error, ErrorCampo):
                self.entradas[error.campo].focus_set()
            return
        self.ventana.destroy()
        self.aplicacion.refrescar()
        if resultado:
            self.aplicacion.documento(*resultado)


class Aplicacion:
    SECCIONES = ('Resumen', 'Usuarios y vehículos', 'Ingresos y salidas',
                 'Reservas', 'Incidencias', 'Tarifario', 'Comprobantes')
    TIPOS = {'Motocicleta': Motocicleta, 'Mototaxi': Mototaxi,
             'Auto': Auto, 'Camioneta': Camioneta}

    def __init__(self, raiz, ruta_datos=None):
        self.raiz = raiz
        self.almacenamiento = Almacenamiento(ruta_datos)
        self.estacionamiento, self.usuarios, self.vehiculos = self.almacenamiento.iniciar()
        self.seccion = 'Resumen'
        self.panel = None
        raiz.title('Estaciona | Trabajo final de POO')
        raiz.geometry('1200x800')
        raiz.resizable(False, False)
        raiz.protocol('WM_DELETE_WINDOW', self.cerrar)
        estilo = ttk.Style(raiz)
        estilo.theme_use('clam')
        estilo.configure('TButton', font=('Segoe UI', 10), padding=(13, 9))
        estilo.configure('Accion.TButton', background='#216AAB', foreground='white')
        estilo.map('Accion.TButton', background=[('active', '#18538A')])
        estilo.configure('Treeview', rowheight=38, font=('Segoe UI', 10),
                         background='white', fieldbackground='white', foreground=TEXTO)
        estilo.configure('Treeview.Heading', font=('Segoe UI', 10, 'bold'), padding=10)
        self.lienzo = tk.Canvas(raiz, width=1200, height=800, highlightthickness=0)
        self.lienzo.pack()
        self.lienzo.bind('<Button-1>', self.pulsar)
        self.refrescar()
        self.reloj = raiz.after(1000, self.actualizar)

    def actualizar(self):
        anteriores = tuple(e.estado for e in self.estacionamiento.espacios)
        self.estacionamiento.actualizar(datetime.now())
        if anteriores != tuple(e.estado for e in self.estacionamiento.espacios):
            self.refrescar()
        self.reloj = self.raiz.after(1000, self.actualizar)

    def cerrar(self):
        if self.guardar_datos():
            self.raiz.after_cancel(self.reloj)
            self.raiz.destroy()

    def guardar_datos(self):
        try:
            self.almacenamiento.guardar(self.estacionamiento, self.usuarios, self.vehiculos)
            return True
        except OSError as error:
            messagebox.showerror('No se pudieron guardar los datos',
                f'Los cambios siguen en esta ventana. No cierre el programa hasta resolver el problema.\n{error}', parent=self.raiz)
            return False

    def pulsar(self, evento):
        if evento.x < 220:
            indice = (evento.y-138)//49
            if 0 <= indice < len(self.SECCIONES):
                self.seccion = self.SECCIONES[indice]
                self.refrescar()
        elif self.seccion == 'Resumen' and 697 <= evento.y <= 740:
            if 785 <= evento.x <= 950:
                self.nuevo_usuario()


    def tabla(self, columnas, filas):
        marco = tk.Frame(self.panel, bg='white')
        marco.pack(fill='both', expand=True, pady=(18, 0))
        self.tabla_actual = ttk.Treeview(marco, columns=columnas, show='headings', selectmode='browse')
        vertical = ttk.Scrollbar(marco, orient='vertical', command=self.tabla_actual.yview)
        horizontal = ttk.Scrollbar(marco, orient='horizontal', command=self.tabla_actual.xview)
        self.tabla_actual.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        marco.rowconfigure(0, weight=1)
        marco.columnconfigure(0, weight=1)
        self.tabla_actual.grid(row=0, column=0, sticky='nsew')
        vertical.grid(row=0, column=1, sticky='ns')
        horizontal.grid(row=1, column=0, sticky='ew')
        for columna in columnas:
            self.tabla_actual.heading(columna, text=columna)
            self.tabla_actual.column(columna, width=max(100, 840//len(columnas)), minwidth=100)
        for fila in filas:
            self.tabla_actual.insert('', 'end', iid=str(fila[0]), values=fila)

    def refrescar(self):
        self.estacionamiento.actualizar(datetime.now())
        self.guardar_datos()
        if self.panel:
            self.panel.destroy()
            self.panel = None
        self.lienzo.delete('all')
        dibujar(self.lienzo, self.seccion, len(self.usuarios), self.estacionamiento)
        if self.seccion == 'Resumen':
            return
        self.panel = tk.Frame(self.raiz, bg='white', padx=22, pady=20)
        self.panel.place(x=253, y=190, width=914, height=550)
        barra = tk.Frame(self.panel, bg='white')
        barra.pack(fill='x')
        def boton(etiqueta, accion):
            ttk.Button(barra, text=etiqueta, command=accion).pack(side='left', padx=(0, 8))
        e = self.estacionamiento
        if self.seccion == 'Usuarios y vehículos':
            boton('Nuevo registro', self.nuevo_usuario)
            boton('Cambiar autorización', self.autorizacion)
            if any(v.propietario is None for v in self.vehiculos):
                boton('Vincular datos anteriores', self.vincular)
            self.tabla(('Código', 'Nombre', 'DNI', 'Placas', 'Autorizado'),
                       [(u.codigo_usuario, u.nombre_completo, u.documento,
                         ', '.join(v.placa for v in self.vehiculos if v.propietario is u) or 'Sin vehículo',
                         'Sí' if u.autorizado else 'No') for u in self.usuarios])
        elif self.seccion == 'Ingresos y salidas':
            boton('Registrar ingreso', self.nuevo_movimiento)
            boton('Cobrar y registrar salida', self.salida)
            boton('Ver ticket', self.ver_ticket)
            self.tabla(('Ticket', 'Placa', 'Usuario', 'Espacio', 'Ingreso', 'Estado'),
                       [(r.codigo, r.vehiculo.placa, r.usuario.nombre_completo, r.espacio.numero,
                         r.entrada.strftime('%d/%m %H:%M'), 'Dentro' if r.salida is None else 'Finalizado') for r in e.registros])
        elif self.seccion == 'Reservas':
            boton('Nueva reserva', lambda: self.nuevo_movimiento(True))
            boton('Cancelar reserva', self.cancelar_reserva)
            self.tabla(('Reserva', 'Placa', 'Espacio', 'Vence', 'Estado'),
                       [(r.codigo, r.vehiculo.placa, r.espacio.numero, r.fin.strftime('%d/%m %H:%M'), r.estado) for r in e.reservas])
        elif self.seccion == 'Incidencias':
            boton('Registrar incidencia', self.nueva_incidencia)
            boton('Ver detalle', self.ver_incidencia)
            self.tabla(('Número', 'Fecha', 'Tipo', 'Descripción'),
                       [(i.codigo, i.momento.strftime('%d/%m %H:%M'), i.tipo, i.descripcion) for i in e.incidencias])
        elif self.seccion == 'Tarifario':
            tk.Label(barra, text='Cobro por hora iniciada · Mínimo una hora', bg='white', fg=GRIS,
                     font=('Segoe UI', 11)).pack(anchor='w')
            self.tabla(('Tipo de vehículo', 'Tarifa por hora'), [(t.capitalize(), f'S/ {v:.2f}') for t, v in e.tarifario.tarifas])
        else:
            boton('Ver comprobante', self.ver_comprobante)
            self.tabla(('Número', 'Ticket', 'Placa', 'Medio de pago', 'Total'),
                       [(p.numero, p.cotizacion.registro.codigo, p.cotizacion.registro.vehiculo.placa,
                         p.medio, f'S/ {p.total:.2f}') for p in e.pagos])

    def seleccionado(self):
        seleccion = self.tabla_actual.selection()
        if not seleccion:
            messagebox.showinfo('Seleccionar registro', 'Seleccione una fila de la tabla.', parent=self.raiz)
            return None
        return seleccion[0]

    def nuevo_usuario(self):
        def guardar(f):
            datos = {'nombre': f.valor('Nombre completo', nombre), 'dni': f.valor('DNI', dni),
                     'placa': f.valor('Placa', placa), 'tipo': self.TIPOS[f.valor('Tipo')].TIPO}
            for campo in ('Marca', 'Modelo', 'Color'):
                datos[campo.lower()] = f.valor(campo, lambda v, c=campo: texto(v, c, 40))
            usuario = registrar(self.usuarios, self.vehiculos, datos)
            return 'Registro completado', f'Código: {usuario.codigo_usuario}\nPropietario: {usuario.nombre_completo}\nPlaca: {datos["placa"]}'
        return Formulario(self, 'Registrar propietario y vehículo',
                          [('Nombre completo', None), ('DNI', None), ('Tipo', list(self.TIPOS)),
                           ('Placa', None), ('Marca', None), ('Modelo', None), ('Color', None)], guardar)

    def vincular(self):
        usuarios = {f'{u.codigo_usuario} · {u.nombre_completo}': u for u in self.usuarios}
        vehiculos = {f'{v.placa} · {v.tipo}': v for v in self.vehiculos if v.propietario is None}
        if not usuarios or not vehiculos:
            return
        def guardar(f):
            vehiculos[f.valor('Vehículo')].asignar_propietario(usuarios[f.valor('Usuario')])
        return Formulario(self, 'Vincular datos anteriores',
                          [('Usuario', list(usuarios)), ('Vehículo', list(vehiculos))], guardar,
                          'Seleccione el propietario real de la placa guardada anteriormente.')

    def nuevo_movimiento(self, reserva=False):
        if not self.usuarios or not self.vehiculos:
            messagebox.showinfo('Datos pendientes', 'Primero registre un usuario y un vehículo.', parent=self.raiz)
            return
        usuarios = {f'{u.codigo_usuario} · {u.nombre_completo}': u for u in self.usuarios}
        vehiculos = {f'{v.placa} · {v.tipo}': v for v in self.vehiculos}
        espacios = {f'{e.numero} · {e.tipo_permitido} · {e.estado}': e for e in self.estacionamiento.espacios}
        campos = [('Usuario', list(usuarios)), ('Vehículo', list(vehiculos)), ('Espacio', [])]
        if reserva:
            campos.append(('Duración en minutos', None))
        def guardar(f):
            u = usuarios[f.valor('Usuario')]
            v = vehiculos.get(f.valor('Vehículo'))
            if v is None or v.propietario is not u:
                raise ErrorCampo('Vehículo', 'El usuario no tiene un vehículo vinculado')
            mensaje = self.impedimento(u, v)
            if mensaje:
                raise ValueError(mensaje)
            elegidos = self.espacios_para(u, v, reserva)
            e = espacios.get(f.valor('Espacio'))
            if e is None or e not in elegidos:
                actualizar_espacios()
                raise ErrorCampo('Espacio', 'No hay un espacio válido seleccionado para este vehículo y usuario.')
            ahora = datetime.now()
            if reserva:
                minutos = f.valor('Duración en minutos', lambda v: entero_positivo(v, 'Duración', 1440))
                r = self.estacionamiento.reservar(u, v, e.numero, ahora, ahora+timedelta(minutes=minutos))
                return 'Reserva registrada', f'Reserva {r.codigo:06}\nPlaca: {v.placa}\nEspacio: {e.numero}\nVence: {r.fin:%d/%m/%Y %H:%M:%S}'
            r = self.estacionamiento.registrar_ingreso(u, v, e.numero, ahora)
            return 'Ticket de ingreso', self.estacionamiento.ticket_ingreso(r)
        f = Formulario(self, 'Nueva reserva' if reserva else 'Registrar ingreso', campos, guardar,
                       'Los espacios se muestran según el vehículo seleccionado.')
        def actualizar_espacios(_=None):
            nonlocal espacios
            u = usuarios[f.valor('Usuario')]
            v = vehiculos.get(f.valor('Vehículo'))
            permitidos = self.espacios_para(u, v, reserva) if v else []
            espacios = {f'{e.numero} · {e.tipo_permitido} · {e.estado}': e for e in self.estacionamiento.espacios}
            opciones = [etiqueta for etiqueta, espacio in espacios.items() if espacio in permitidos]
            entrada = f.entradas['Espacio']
            anterior = entrada.get()
            entrada.configure(values=opciones, state='readonly' if opciones else 'disabled')
            entrada.set(anterior if anterior in opciones else opciones[0] if opciones else '')
            mensaje = self.impedimento(u, v)
            f.error.configure(text=mensaje or ('' if opciones else 'No hay espacios disponibles para este tipo de vehículo.'))
        def actualizar_vehiculo(_=None):
            u = usuarios[f.valor('Usuario')]
            opciones = [etiqueta for etiqueta, v in vehiculos.items() if v.propietario is u]
            entrada = f.entradas['Vehículo']
            entrada.configure(values=opciones, state='readonly' if opciones else 'disabled')
            entrada.set(opciones[0] if opciones else '')
            actualizar_espacios()
        f.entradas['Usuario'].bind('<<ComboboxSelected>>', actualizar_vehiculo)
        f.entradas['Vehículo'].bind('<<ComboboxSelected>>', actualizar_espacios)
        actualizar_vehiculo()
        return f

    def impedimento(self, usuario, vehiculo):
        if any(r.usuario.codigo_usuario == usuario.codigo_usuario and r.salida is None
               for r in self.estacionamiento.registros):
            return 'El usuario ya está dentro del garaje.'
        if not usuario.autorizado:
            return 'El usuario no está autorizado.'
        if vehiculo is None or vehiculo.propietario is not usuario:
            return 'El usuario no tiene un vehículo vinculado. Revise el registro.'
        return ''

    def espacios_para(self, usuario, vehiculo, reserva=False):
        ahora = datetime.now()
        e = self.estacionamiento
        e.actualizar(ahora)
        if self.impedimento(usuario, vehiculo) or any(r.vehiculo.placa == vehiculo.placa and r.salida is None for r in e.registros):
            return []
        activa = next((r for r in e.reservas if r.estado == 'activa' and r.vehiculo.placa == vehiculo.placa), None)
        if activa:
            if reserva or activa.usuario is not usuario or not activa.es_valida(ahora):
                return []
            return [activa.espacio] if activa.espacio.admite(vehiculo) else []
        return [espacio for espacio in e.espacios if espacio.admite(vehiculo) and espacio.esta_disponible()]

    def salida(self):
        identificador = self.seleccionado()
        if identificador is None:
            return
        try:
            cotizacion = self.estacionamiento.cotizar_salida(int(identificador), datetime.now())
        except ValueError as error:
            messagebox.showerror('No se puede cobrar', str(error), parent=self.raiz)
            return
        def guardar(f):
            medio = f.valor('Medio de pago')
            recibido, referencia = None, ''
            if medio == 'efectivo':
                recibido = f.valor('Efectivo recibido S/', importe)
                if recibido < cotizacion.total:
                    raise ErrorCampo('Efectivo recibido S/', 'El efectivo recibido no cubre el total')
            else:
                referencia = f.valor('Referencia de operación', lambda v: texto(v, 'Referencia de operación', 60))
            if not messagebox.askyesno('Confirmar cobro', f'¿Confirma el pago de S/ {cotizacion.total:.2f} y la salida?', parent=f.ventana):
                raise ValueError('El cobro no se registró. Puede corregir los datos o cancelar.')
            pago = self.estacionamiento.cobrar_salida(cotizacion, medio, recibido, referencia)
            return 'Comprobante de pago', pago.comprobante()
        f = Formulario(self, 'Cobrar y registrar salida', [('Medio de pago', list(Pago.MEDIOS)),
                        ('Efectivo recibido S/', None), ('Referencia de operación', None)], guardar,
                        cotizacion.detalle()+'\nLa hora de salida se fija al abrir este cobro. Verifique los pagos digitales antes de confirmar.')
        f.ventana.geometry('550x670')
        def cambiar(_=None):
            efectivo = f.valor('Medio de pago') == 'efectivo'
            f.entradas['Efectivo recibido S/'].configure(state='normal' if efectivo else 'disabled')
            f.entradas['Referencia de operación'].configure(state='disabled' if efectivo else 'normal')
        f.entradas['Medio de pago'].bind('<<ComboboxSelected>>', cambiar)
        cambiar()
        return f

    def autorizacion(self):
        cod = self.seleccionado()
        if cod is not None:
            u = next(u for u in self.usuarios if u.codigo_usuario == cod)
            if messagebox.askyesno('Autorización', f'¿Desea {"bloquear" if u.autorizado else "autorizar"} a {u.nombre_completo}?', parent=self.raiz):
                u.autorizado = not u.autorizado
                self.refrescar()

    def cancelar_reserva(self):
        cod = self.seleccionado()
        if cod is None:
            return
        if messagebox.askyesno('Cancelar reserva', '¿Desea cancelar la reserva seleccionada?', parent=self.raiz):
            try:
                self.estacionamiento.actualizar(datetime.now())
                self.estacionamiento.cancelar_reserva(int(cod))
            except ValueError as error:
                messagebox.showerror('Reserva', str(error), parent=self.raiz)
            self.refrescar()

    def nueva_incidencia(self):
        def guardar(f):
            tipo = f.valor('Tipo', lambda v: texto(v, 'Tipo', 40))
            descripcion = f.valor('Descripción', lambda v: texto(v, 'Descripción', 300))
            self.estacionamiento.registrar_incidencia(datetime.now(), tipo, descripcion)
        return Formulario(self, 'Registrar incidencia', [('Tipo', None), ('Descripción', None)], guardar)

    def ver_incidencia(self):
        cod = self.seleccionado()
        if cod is not None:
            i = next(i for i in self.estacionamiento.incidencias if i.codigo == int(cod))
            self.documento('Incidencia', f'{i.momento:%d/%m/%Y %H:%M:%S}\n{i.detalle()}')

    def ver_ticket(self):
        cod = self.seleccionado()
        if cod is not None:
            r = next(r for r in self.estacionamiento.registros if r.codigo == int(cod))
            self.documento('Ticket de ingreso', self.estacionamiento.ticket_ingreso(r))

    def ver_comprobante(self):
        cod = self.seleccionado()
        if cod is not None:
            p = next(p for p in self.estacionamiento.pagos if p.numero == int(cod))
            self.documento('Comprobante de pago', p.comprobante())

    def documento(self, titulo, contenido):
        ventana = tk.Toplevel(self.raiz)
        ventana.title(titulo)
        ventana.geometry('660x520')
        ventana.transient(self.raiz)
        campo = tk.Text(ventana, font=('Consolas', 11), wrap='word', padx=22, pady=22)
        campo.pack(fill='both', expand=True)
        campo.insert('1.0', contenido.strip())
        campo.configure(state='disabled')
        def guardar():
            destino = filedialog.asksaveasfilename(parent=ventana, defaultextension='.txt',
                        filetypes=[('Documento de texto', '*.txt')], initialfile=titulo.replace(' ', '_')+'.txt')
            if destino:
                try:
                    Path(destino).write_text(contenido.strip(), encoding='utf-8')
                except OSError as error:
                    messagebox.showerror('No se pudo guardar', str(error), parent=ventana)
        ttk.Button(ventana, text='Guardar como texto', command=guardar).pack(pady=12)


def ejecutar():
    raiz = tk.Tk()
    raiz.withdraw()
    try:
        Aplicacion(raiz)
    except (OSError, ValueError) as error:
        messagebox.showerror('No se pudo abrir el sistema', str(error), parent=raiz)
        raiz.destroy()
        return
    raiz.deiconify()
    raiz.mainloop()


if __name__ == '__main__':
    ejecutar()
