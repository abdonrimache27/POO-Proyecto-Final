from validaciones import codigo as validar_codigo, placa as validar_placa, entero_positivo
from datetime import datetime, timedelta
from personas import Usuario, Operador
from vehiculo import Vehiculo
from estacionamiento import Estacionamiento


def buscar(coleccion, atributo, valor):
    for objeto in coleccion:
        if getattr(objeto, atributo) == valor:
            return objeto
    raise ValueError('No se encontró el dato solicitado')


def ejecutar():
    estacionamiento = Estacionamiento('Estacionamiento UNSCH')
    for numero, tipo in [('A01', 'auto'), ('A02', 'auto'), ('M01', 'moto')]:
        estacionamiento.agregar_espacio(numero, 'Principal', tipo)
    usuarios = []
    vehiculos = []
    operador = Operador('Operador de turno', '00000000', 'OP01')
    print(estacionamiento.nombre)
    operador.mostrar_informacion()
    while True:
        print('\n1. Registrar usuario\n2. Registrar vehículo\n3. Ver espacios'
              '\n4. Registrar ingreso\n5. Registrar salida\n6. Reservar espacio'
              '\n7. Cancelar reserva\n8. Registrar incidencia\n9. Ver registros'
              '\n10. Ver usuarios y vehículos\n11. Cambiar autorización\n0. Salir')
        opcion = input('Seleccione una opción: ').strip()
        try:
            if opcion == '0':
                print('Sesión finalizada.'); break
            elif opcion == '1':
                codigo = validar_codigo(input('Código de usuario: '))
                if any(u.codigo_usuario == codigo for u in usuarios) or not codigo:
                    raise ValueError('Código vacío o repetido')
                usuario = Usuario(input('Nombre completo: '), input('DNI (8 dígitos): '), codigo)
                if any(u.documento == usuario.documento for u in usuarios):
                    raise ValueError('El DNI ya está registrado')
                usuarios.append(usuario)
                print('Usuario registrado')
            elif opcion == '2':
                placa = validar_placa(input('Placa: '))
                if any(v.placa == placa for v in vehiculos):
                    raise ValueError('La placa ya está registrada')
                vehiculo = Vehiculo(placa, input('Marca: '), input('Modelo: '),
                                    input('Color: '), input('Tipo (auto/moto): ').strip().lower())
                vehiculos.append(vehiculo)
                print('Vehículo registrado')
            elif opcion == '3':
                print('Disponibles:', estacionamiento.contar_disponibles(datetime.now()))
                for espacio in estacionamiento.espacios:
                    print(espacio.numero, espacio.tipo_permitido, espacio.estado)
            elif opcion in ('4', '6'):
                usuario = buscar(usuarios, 'codigo_usuario', validar_codigo(input('Código de usuario: ')))
                vehiculo = buscar(vehiculos, 'placa', validar_placa(input('Placa: ')))
                numero = input('Espacio: ').strip().upper()
                ahora = datetime.now()
                if opcion == '4':
                    registro = estacionamiento.registrar_ingreso(usuario, vehiculo, numero, ahora)
                    print('Ingreso registrado. Número:', registro.codigo)
                else:
                    minutos = entero_positivo(input('Duración de la reserva en minutos (1 a 1440): '), 'Duración', 1440)
                    reserva = estacionamiento.reservar(usuario, vehiculo, numero, ahora,
                                                       ahora + timedelta(minutes=minutos))
                    print('Reserva registrada. Número:', reserva.codigo)
            elif opcion == '5':
                minutos = estacionamiento.registrar_salida(entero_positivo(input('Número de registro: '), 'Registro'), datetime.now())
                print('Salida registrada. Permanencia:', minutos, 'minutos')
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
