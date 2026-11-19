"""Guardado local en JSON mediante escritura y reemplazo atómicos."""
import json
import os
import tempfile
from pathlib import Path
from estacionamiento import Estacionamiento
from personas import Usuario
from vehiculo import Motocicleta, Mototaxi, Auto, Camioneta


class Almacenamiento:
    def __init__(self, ruta):
        self.ruta = Path(ruta)

    def guardar(self, estacionamiento, usuarios, vehiculos):
        datos = {'version': 1,
                 'usuarios': [{'nombre': u.nombre_completo, 'dni': u.documento,
                               'codigo': u.codigo_usuario, 'autorizado': u.autorizado} for u in usuarios],
                 'vehiculos': [{'tipo': v.tipo, 'placa': v.placa, 'marca': v.marca,
                                'modelo': v.modelo, 'color': v.color} for v in vehiculos],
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
            datos = json.loads(self.ruta.read_text(encoding='utf-8'))
            if datos['version'] != 1:
                raise ValueError('Versión del archivo no compatible')
            usuarios = [Usuario(u['nombre'], u['dni'], u['codigo'], u['autorizado']) for u in datos['usuarios']]
            clases = {'motocicleta': Motocicleta, 'mototaxi': Mototaxi, 'auto': Auto, 'camioneta': Camioneta}
            vehiculos = [clases[v['tipo']](v['placa'], v['marca'], v['modelo'], v['color']) for v in datos['vehiculos']]
            estacionamiento = Estacionamiento.restaurar(datos['estacionamiento'],
                                {u.codigo_usuario: u for u in usuarios}, {v.placa: v for v in vehiculos})
            return estacionamiento, usuarios, vehiculos
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            raise ValueError(f'No se pudo leer {self.ruta}. El archivo se conserva sin cambios. Detalle: {error}') from error
