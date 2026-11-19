"""Paleta y dibujo del panel principal de Tkinter."""

FONDO = '#F3F6FA'
AZUL = '#14263F'
TEXTO = '#20324C'
GRIS = '#687B91'
VERDE = '#147D64'


def dibujar(c, seccion='Resumen', usuarios=0, estacionamiento=None):
    c.create_rectangle(0, 0, 1200, 800, fill=FONDO, outline=FONDO)
    c.create_rectangle(0, 0, 220, 800, fill=AZUL, outline=AZUL)
    def t(x, y, s, size=11, color=TEXTO, bold=False):
        c.create_text(x, y, text=s, anchor='nw', fill=color,
                      font=('Segoe UI', size, 'bold' if bold else 'normal'))
    def caja(x, y, w, h, color='white', borde='#E1E7EF'):
        c.create_rectangle(x, y, x+w, y+h, fill=color, outline=borde)
    caja(24, 29, 38, 38, '#28B79B', '#28B79B')
    t(35, 30, 'P', 22, 'white', True)
    t(74, 30, 'ESTACIONA', 14, 'white', True)
    t(75, 54, 'Gestión de estacionamiento', 8, '#ADBDD1')
    t(26, 113, 'PRINCIPAL', 9, '#8FA3BD', True)
    for i, item in enumerate(['Resumen', 'Usuarios', 'Vehículos', 'Ingresos y salidas',
                              'Reservas', 'Incidencias', 'Tarifario', 'Comprobantes']):
        y = 146 + i*49
        if item == seccion:
            caja(14, y-8, 192, 39, '#2B4260', '#2B4260')
            caja(14, y-8, 3, 39, '#28B79B', '#28B79B')
        t(29, y, f'{i+1:02}', 10, '#8FA3BD')
        t(61, y-1, item, 11, 'white' if item == seccion else '#C0CDDC', item == seccion)
    t(26, 714, 'TRABAJO FINAL DE POO', 9, '#9DB0C7', True)
    t(26, 737, 'Operador de turno', 10, 'white')
    caja(220, 0, 980, 78)
    t(252, 25, 'Estacionamiento UNSCH', 16, TEXTO, True)
    t(978, 30, '●  Sesión local', 10, VERDE)
    t(252, 107, 'Panel general' if seccion == 'Resumen' else seccion, 25, TEXTO, True)
    t(253, 151, 'Disponibilidad y operaciones de tu estacionamiento en un solo lugar.', 11, GRIS)
    if seccion != 'Resumen':
        caja(252, 190, 916, 550)
        t(278, 215, seccion, 16, TEXTO, True)
        t(278, 255, 'Selecciona una acción para continuar.', 11, GRIS)
        return
    espacios = estacionamiento.espacios if estacionamiento else ()
    libres = sum(e.esta_disponible() for e in espacios) if estacionamiento else 20
    dentro = sum(r.salida is None for r in estacionamiento.registros) if estacionamiento else 0
    reservas = sum(r.estado == 'activa' for r in estacionamiento.reservas) if estacionamiento else 0
    cobros = sum(p.total for p in estacionamiento.pagos) if estacionamiento else 0
    for i, (titulo, valor, detalle, color) in enumerate([
        ('Espacios disponibles', str(libres), 'De 20 espacios habilitados', VERDE),
        ('Vehículos dentro', str(dentro), 'Ingresos activos', '#3473C8'),
        ('Reservas activas', str(reservas), 'Espacios por utilizar', '#B67B16'),
        ('Cobros registrados', f'S/ {cobros:.2f}', 'Durante esta sesión', TEXTO)]):
        x = 252+i*233
        caja(x, 194, 217, 130)
        t(x+17, 210, titulo, 10, GRIS)
        t(x+17, 237, valor, 27, color, True)
        t(x+17, 294, detalle, 9, GRIS)
    caja(252, 346, 916, 305)
    t(275, 365, 'Mapa de espacios', 16, TEXTO, True)
    t(795, 374, '● Disponible', 9, VERDE)
    t(903, 374, '● Ocupado', 9, '#C25555')
    t(1005, 374, '● Reservado', 9, '#B67B16')
    for fila, (tipo, prefijo) in enumerate([('Autos', 'A'), ('Motocicletas', 'M'),
                                            ('Mototaxis', 'T'), ('Camionetas', 'C')]):
        y = 416+fila*55
        t(277, y+10, tipo, 11, TEXTO, True)
        for n in range(5):
            x = 431+n*142
            numero = f'{prefijo}{n+1:02}'
            espacio = next((e for e in espacios if e.numero == numero), None)
            estado = espacio.estado if espacio else 'disponible'
            fondo, color, etiqueta = {'disponible': ('#EAF7F2', VERDE, 'Libre'),
                                      'ocupado': ('#FCEEEE', '#B54141', 'Ocupado'),
                                      'reservado': ('#FFF5DE', '#996812', 'Reserva')}[estado]
            caja(x, y, 125, 41, fondo, fondo)
            t(x+12, y+10, numero, 11, color, True)
            t(x+52, y+12, etiqueta, 9, color)
    caja(252, 673, 916, 96)
    t(275, 690, 'Comienza una operación', 13, TEXTO, True)
    t(275, 721, f'{usuarios} usuarios registrados · 5 espacios por tipo de vehículo', 10, GRIS)
    caja(785, 697, 165, 43, 'white', '#CAD6E3')
    t(806, 709, 'Registrar usuario', 10, TEXTO, True)
    caja(967, 697, 176, 43, '#216AAB', '#216AAB')
    t(991, 709, 'Registrar ingreso', 10, 'white', True)

