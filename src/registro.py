"""Registro conjunto de un propietario y su vehículo."""
from personas import Usuario
from vehiculo import Vehiculo


def registrar(usuarios, vehiculos, datos):
    numeros = [int(u.codigo_usuario[4:]) for u in usuarios
               if u.codigo_usuario.startswith('REG-') and u.codigo_usuario[4:].isdigit()]
    codigo = f'REG-{max(numeros, default=0) + 1:04}'
    usuario = Usuario(datos['nombre'], datos['dni'], codigo)
    datos_vehiculo = {'modelo': 'No especificado', 'color': 'No especificado', **datos}
    vehiculo = Vehiculo.desde_diccionario(datos_vehiculo)
    if any(u.documento == usuario.documento for u in usuarios):
        raise ValueError('El DNI ya está registrado')
    if any(v.placa == vehiculo.placa for v in vehiculos):
        raise ValueError('La placa ya está registrada')
    vehiculo.asignar_propietario(usuario)
    usuarios.append(usuario)
    vehiculos.append(vehiculo)
    return usuario
