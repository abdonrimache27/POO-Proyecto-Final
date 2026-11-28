from almacenamiento import Almacenamiento
from validaciones import codigo as validar_codigo, placa as validar_placa, entero_positivo
from datetime import datetime, timedelta
from personas import Usuario, Operador
from vehiculo import Motocicleta, Mototaxi, Auto, Camioneta
from validaciones import dni, nombre, texto
from cobros import Pago, importe


def buscar(coleccion, atributo, valor):
    for objeto in coleccion:
        if getattr(objeto, atributo) == valor:
            return objeto
    raise ValueError('No se encontró el dato solicitado')


def solicitar(mensaje, validar):
    while True:
        valor = input(mensaje)
        if valor.strip().lower() == '/cancelar':
            raise ValueError('Operación cancelada')
        try:
            return validar(valor)
        except ValueError as error:
            print(error)


def unico(valor, objetos, atributo, validar, mensaje):
    valor = validar(valor)
    if any(getattr(objeto, atributo) == valor for objeto in objetos):
        raise ValueError(mensaje)
    return valor


def elegir_vehiculo():
    print('1. Motocicleta  2. Mototaxi  3. Auto  4. Camioneta')
    numero = solicitar('Tipo de vehículo: ',
                       lambda v: entero_positivo(v, 'Opción', 4))
    return (Motocicleta, Mototaxi, Auto, Camioneta)[numero - 1]


def cobrar(estacionamiento):
    codigo = solicitar('Número de ticket: ', entero_positivo)
    cotizacion = estacionamiento.cotizar_salida(codigo, datetime.now())
    print(cotizacion.detalle())
    print('La hora de salida se fija al iniciar este cobro.')
    for i, medio in enumerate(Pago.MEDIOS, 1):
        print(f'{i}. {medio.capitalize()}')
    numero = solicitar('Medio de pago: ',
                       lambda v: entero_positivo(v, 'Opción', len(Pago.MEDIOS)))
    medio = Pago.MEDIOS[numero - 1]
    recibido = None
    referencia = ''
    if medio == 'efectivo':
        def validar_efectivo(valor):
            monto = importe(valor)
            if monto < cotizacion.total:
                raise ValueError('El efectivo no cubre el total. Ingrese otro importe.')
            return monto
        recibido = solicitar('Efectivo recibido S/: ', validar_efectivo)
    else:
        referencia = solicitar('Referencia de operación (sin datos de tarjeta): ',
                               lambda v: texto(v, 'Referencia', 60))
        print('Verifique la operación antes de confirmar su registro.')
    confirmar = solicitar('¿Confirmar pago y salida? (s/n): ', respuesta_si_no)
    if not confirmar:
        print('Cobro cancelado. El vehículo continúa dentro.')
        return
    pago = estacionamiento.cobrar_salida(cotizacion, medio, recibido, referencia)
    print(pago.comprobante())


def respuesta_si_no(valor):
    valor = valor.strip().lower()
    if valor not in ('s', 'n'):
        raise ValueError('Responda s o n')
    return valor == 's'


def ejecutar(ruta_datos=None):
    almacen = Almacenamiento(ruta_datos)
    estacionamiento, usuarios, vehiculos = almacen.iniciar()
    try:
        menu(estacionamiento, usuarios, vehiculos, almacen)
    finally:
        almacen.guardar(estacionamiento, usuarios, vehiculos)


def menu(estacionamiento, usuarios, vehiculos, almacen):
    operador = Operador('Operador de turno', '00000000', 'OP01')
    print(estacionamiento.nombre)
    operador.mostrar_informacion()
    while True:
        try:
            almacen.guardar(estacionamiento, usuarios, vehiculos)
        except OSError as error:
            print('No se pudo guardar. Los datos siguen en memoria:', error)
            input('Resuelva el problema y pulse Enter para reintentar: ')
            continue
        print('\n' + '|' * 18 + ' MENÚ PRINCIPAL ' + '|' * 18)
        print('\n1. Registrar usuario\n2. Registrar vehículo\n3. Ver espacios'
              '\n4. Registrar ingreso\n5. Registrar salida\n6. Reservar espacio'
              '\n7. Cancelar reserva\n8. Registrar incidencia\n9. Ver registros'
              '\n10. Ver usuarios y vehículos\n11. Cambiar autorización'
              '\n12. Ver tarifario\n13. Ver comprobantes\n0. Salir')
        print('─' * 52)
        opcion = input('Seleccione una opción: ').strip()
        if opcion != '0':
            titulos = {'1': 'REGISTRAR USUARIO', '2': 'REGISTRAR VEHÍCULO',
                       '3': 'ESPACIOS DE ESTACIONAMIENTO', '4': 'TICKET DE INGRESO',
                       '5': 'SALIDA Y COBRO', '6': 'RESERVAR ESPACIO',
                       '7': 'CANCELAR RESERVA', '8': 'REGISTRAR INCIDENCIA',
                       '9': 'REGISTROS', '10': 'USUARIOS Y VEHÍCULOS',
                       '11': 'AUTORIZACIÓN', '12': 'TARIFARIO', '13': 'COMPROBANTES'}
            print('\n' + '=' * 52)
            print(titulos.get(opcion, 'OPCIÓN NO VÁLIDA').center(52))
            print('=' * 52)
        try:
            if opcion == '0':
                print('Sesión finalizada.'); break
            elif opcion == '1':
                codigo = solicitar('Código de usuario: ', lambda v: unico(
                    v, usuarios, 'codigo_usuario', validar_codigo, 'El código ya existe'))
                nombres = solicitar('Nombre completo: ', nombre)
                documento = solicitar('DNI: ', lambda v: unico(
                    v, usuarios, 'documento', dni, 'El DNI ya está registrado'))
                usuarios.append(Usuario(nombres, documento, codigo))
                print('Usuario registrado')
            elif opcion == '2':
                clase = elegir_vehiculo()
                placa = solicitar('Placa: ', lambda v: unico(
                    v, vehiculos, 'placa', validar_placa, 'La placa ya está registrada'))
                marca = solicitar('Marca: ', lambda v: texto(v, 'Marca', 40))
                modelo = solicitar('Modelo: ', lambda v: texto(v, 'Modelo', 40))
                color = solicitar('Color: ', lambda v: texto(v, 'Color', 40))
                vehiculos.append(clase(placa, marca, modelo, color))
                print('Vehículo registrado')
            elif opcion == '3':
                disponibles = estacionamiento.contar_disponibles(datetime.now())
                print(f'Total: {len(estacionamiento.espacios)} | Disponibles: {disponibles}')
                print('-' * 52)
                print(f'{"ESPACIO":<12}{"VEHÍCULO":<20}{"ESTADO":<20}')
                print('-' * 52)
                for tipo in ('auto', 'motocicleta', 'mototaxi', 'camioneta'):
                    plazas = [e for e in estacionamiento.espacios if e.tipo_permitido == tipo]
                    for espacio in plazas:
                        print(f'{espacio.numero:<12}{espacio.tipo_permitido.capitalize():<20}'
                              f'{espacio.estado.capitalize():<20}')
                    libres = sum(e.esta_disponible() for e in plazas)
                    print(f'Disponibles de {tipo}: {libres} / {len(plazas)}')
                    print('-' * 52)
            elif opcion in ('4', '6'):
                usuario = buscar(usuarios, 'codigo_usuario', validar_codigo(input('Código de usuario: ')))
                vehiculo = buscar(vehiculos, 'placa', validar_placa(input('Placa: ')))
                numero = input('Espacio: ').strip().upper()
                ahora = datetime.now()
                if opcion == '4':
                    registro = estacionamiento.registrar_ingreso(usuario, vehiculo, numero, ahora)
                    print(estacionamiento.ticket_ingreso(registro))
                else:
                    minutos = entero_positivo(input('Duración de la reserva en minutos (1 a 1440): '), 'Duración', 1440)
                    reserva = estacionamiento.reservar(usuario, vehiculo, numero, ahora,
                                                       ahora + timedelta(minutes=minutos))
                    print('Reserva registrada. Número:', reserva.codigo)
            elif opcion == '5':
                cobrar(estacionamiento)
            elif opcion == '7':
                estacionamiento.actualizar(datetime.now())
                estacionamiento.cancelar_reserva(entero_positivo(input('Número de reserva: '), 'Reserva'))
                print('Reserva cancelada')
            elif opcion == '8':
                evento = estacionamiento.registrar_incidencia(datetime.now(), input('Tipo: '),
                                                              input('Descripción: '))
                print(evento.detalle())
            elif opcion == '9':
                estacionamiento.actualizar(datetime.now())
                for registro in estacionamiento.registros:
                    print(registro.codigo, registro.usuario.nombre_completo,
                          registro.vehiculo.placa, registro.espacio.numero,
                          registro.entrada, registro.salida or 'Dentro')
                for reserva in estacionamiento.reservas:
                    print('Reserva', reserva.codigo, reserva.vehiculo.placa, reserva.estado)
                for incidencia in estacionamiento.incidencias:
                    print(incidencia.detalle())
            elif opcion == '10':
                for usuario in usuarios:
                    usuario.mostrar_informacion()
                for vehiculo in vehiculos:
                    print(vehiculo.placa, vehiculo.marca, vehiculo.tipo)
            elif opcion == '11':
                usuario = buscar(usuarios, 'codigo_usuario', validar_codigo(input('Código de usuario: ')))
                respuesta = input('¿Autorizar ingreso? (s/n): ').strip().lower()
                if respuesta not in ('s', 'n'):
                    raise ValueError('Responda s o n')
                usuario.autorizado = respuesta == 's'
                print('Autorización actualizada')
            elif opcion == '12':
                print('TARIFARIO EN SOLES POR HORA INICIADA')
                for tipo, tarifa in estacionamiento.tarifario.tarifas:
                    print(f'{tipo.capitalize()}: S/ {tarifa:.2f}')
                print('Tarifas de ejemplo. Mínimo: una hora. Fracción: hora completa.')
            elif opcion == '13':
                if not estacionamiento.pagos:
                    print('No hay pagos registrados')
                for pago in estacionamiento.pagos:
                    print(pago.comprobante())
            else:
                print('Opción no válida')
        except (ValueError, OverflowError) as error:
            print('No se pudo realizar la operación:', error)
        except (EOFError, KeyboardInterrupt):
            print('\nSesión finalizada.'); break


if __name__ == '__main__':
    try:
        ejecutar()
    except (EOFError, KeyboardInterrupt):
        print('\nSesión finalizada.')
    except (OSError, ValueError) as error:
        print('No se pudo abrir o guardar el archivo de datos:', error)
