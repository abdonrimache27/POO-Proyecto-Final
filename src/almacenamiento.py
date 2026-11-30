"""Guardado local en JSON mediante escritura y reemplazo atómicos."""
import json
import os
import tempfile
from pathlib import Path
from estacionamiento import Estacionamiento
from personas import Usuario
from vehiculo import Vehiculo
from errores import ArchivoDatosInvalido


class Almacenamiento:
    def __init__(self, ruta=None):
        self.ruta = Path(ruta) if ruta is not None else (
            Path(__file__).resolve().parents[1] / "datos" / "estacionamiento.json")

    def guardar(self, estacionamiento, usuarios, vehiculos):
        datos = {'version': 1,
                 'usuarios': [u.a_diccionario() for u in usuarios],
                 'vehiculos': [v.a_diccionario() for v in vehiculos],
                 'estacionamiento': estacionamiento.exportar()}
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=self.ruta.parent,
                                             prefix='estacionamiento_', suffix='.tmp', delete=False) as archivo:
                temporal = Path(archivo.name)
                json.dump(datos, archivo, ensure_ascii=False, indent=2)
                archivo.flush()
                os.fsync(archivo.fileno())
            os.replace(temporal, self.ruta)
        finally:
            if temporal and temporal.exists():
                temporal.unlink()

    def cargar(self):
        if not self.ruta.exists():
            return None
        try:
            with self.ruta.open(encoding='utf-8') as archivo:
                datos = json.load(archivo)
            if datos['version'] != 1:
                raise ValueError('Versión del archivo no compatible')
            usuarios = [Usuario.desde_diccionario(u) for u in datos['usuarios']]
            vehiculos = [Vehiculo.desde_diccionario(v) for v in datos['vehiculos']]
            propietarios = {u.codigo_usuario: u for u in usuarios}
            for vehiculo, guardado in zip(vehiculos, datos['vehiculos']):
                if guardado.get('propietario') is not None:
                    vehiculo.asignar_propietario(propietarios[guardado['propietario']])
            for valores in ([u.codigo_usuario for u in usuarios],
                            [u.documento for u in usuarios], [v.placa for v in vehiculos]):
                if len(valores) != len(set(valores)):
                    raise ValueError('El archivo contiene códigos, DNI o placas duplicados')
            estacionamiento = Estacionamiento.restaurar(datos['estacionamiento'],
                                {u.codigo_usuario: u for u in usuarios}, {v.placa: v for v in vehiculos})
            return estacionamiento, usuarios, vehiculos
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            raise ArchivoDatosInvalido(f'No se pudo leer {self.ruta}. El archivo se conserva sin cambios. Detalle: {error}') from error

    def iniciar(self):
        """Recupera los datos o prepara los veinte espacios iniciales."""
        guardados = self.cargar()
        if guardados is not None:
            return guardados
        estacionamiento = Estacionamiento('Estacionamiento UNSCH')
        for prefijo, tipo in [('A', 'auto'), ('M', 'motocicleta'),
                              ('T', 'mototaxi'), ('C', 'camioneta')]:
            for numero in range(1, 6):
                estacionamiento.agregar_espacio(f'{prefijo}{numero:02}', tipo.capitalize(), tipo)
        return estacionamiento, [], []
