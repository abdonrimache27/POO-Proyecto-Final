"""Servidor para prácticas en una red local de confianza (un solo proceso)."""
import argparse
import copy
import json
import threading
import time
import uuid
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from almacenamiento import Almacenamiento
from registro import registrar
from cobros import Pago
from validaciones import entero_positivo


class SistemaCompartido:
    def __init__(self, ruta=None):
        self.almacen = Almacenamiento(ruta)
        self.estacionamiento, self.usuarios, self.vehiculos = self.almacen.iniciar()
        self.cerrojo = threading.RLock()
        self.cotizaciones = {}

    def buscar(self, elementos, atributo, valor):
        encontrado = next((x for x in elementos if getattr(x, atributo) == valor), None)
        if encontrado is None:
            raise ValueError('Seleccione un elemento existente')
        return encontrado

    def estado(self):
        e = self.estacionamiento
        datos = e.exportar()
        datos['usuarios'] = [u.a_diccionario() for u in self.usuarios]
        datos['vehiculos'] = [v.a_diccionario() for v in self.vehiculos]
        datos['espacios'] = [dict(numero=s.numero, tipo=s.tipo_permitido, estado=s.estado)
                             for s in e.espacios]
        datos['comprobantes'] = [p.comprobante() for p in e.pagos]
        datos['medios'] = Pago.MEDIOS
        return datos

    def operar(self, accion, datos):
        # Validar, modificar y guardar forman una sola sección crítica.
        with self.cerrojo:
            respaldo = copy.deepcopy((self.estacionamiento, self.usuarios, self.vehiculos))
            try:
                e = self.estacionamiento
                antes = [(r.codigo, r.estado) for r in e.reservas]
                e.actualizar(datetime.now())
                resultado = self.ejecutar(accion, datos)
                despues = [(r.codigo, r.estado) for r in e.reservas]
                if accion not in ('estado', 'cotizar') or antes != despues:
                    self.almacen.guardar(e, self.usuarios, self.vehiculos)
                return resultado
            except Exception:
                self.estacionamiento, self.usuarios, self.vehiculos = respaldo
                self.cotizaciones.clear()
                raise

    def ejecutar(self, accion, d):
        e = self.estacionamiento
        ahora = datetime.now()
        if accion == 'estado':
            return self.estado()
        if accion == 'registro':
            u = registrar(self.usuarios, self.vehiculos, d)
            return {'mensaje': f'Registro {u.codigo_usuario} guardado correctamente'}
        elif accion == 'vincular':
            u = self.buscar(self.usuarios, 'codigo_usuario', d['usuario'])
            v = self.buscar(self.vehiculos, 'placa', d['vehiculo'])
            v.asignar_propietario(u)
        elif accion in ('ingreso', 'reserva'):
            u = self.buscar(self.usuarios, 'codigo_usuario', d['usuario'])
            v = self.buscar(self.vehiculos, 'placa', d['vehiculo'])
            if v.propietario is not u:
                raise ValueError('La placa no está vinculada al propietario seleccionado')
            if accion == 'ingreso':
                r = e.registrar_ingreso(u, v, d['espacio'], ahora)
                return {'mensaje': e.ticket_ingreso(r)}
            minutos = entero_positivo(d['minutos'], 'Minutos', 1440)
            e.reservar(u, v, d['espacio'], ahora, ahora + timedelta(minutes=minutos))
        elif accion == 'cancelar':
            e.cancelar_reserva(int(d['codigo']))
        elif accion == 'autorizar':
            u = self.buscar(self.usuarios, 'codigo_usuario', d['codigo'])
            if not isinstance(d['autorizado'], bool):
                raise ValueError('Autorización inválida')
            u.autorizado = d['autorizado']
        elif accion == 'tarifa':
            e.tarifario.actualizar(d['tipo'], d['importe'])
        elif accion == 'incidencia':
            e.registrar_incidencia(ahora, d['tipo'], d['descripcion'])
        elif accion == 'cotizar':
            self.cotizaciones = {k: v for k, v in self.cotizaciones.items() if v[1] > time.monotonic()}
            if len(self.cotizaciones) >= 200:
                raise ValueError('Hay demasiadas cotizaciones pendientes; espere un minuto')
            c = e.cotizar_salida(int(d['codigo']), ahora)
            token = uuid.uuid4().hex
            self.cotizaciones[token] = (c, time.monotonic() + 60)
            return {'token': token, 'mensaje': c.detalle(), 'total': str(c.total)}
        elif accion == 'salida':
            c, vence = self.cotizaciones.get(d['token'], (None, 0))
            if c is None or time.monotonic() >= vence:
                raise ValueError('Cotización vencida o invalidada. Vuelva a consultar el cobro')
            p = e.cobrar_salida(c, d['medio'], d.get('recibido'), d.get('referencia', ''))
            del self.cotizaciones[d['token']]
            return {'mensaje': p.comprobante()}
        else:
            raise ValueError('Operación desconocida')
        return {'mensaje': 'Operación guardada correctamente'}


def crear_servidor(host, puerto, ruta=None):
    sistema = SistemaCompartido(ruta)

    class Solicitud(BaseHTTPRequestHandler):
        def responder(self, estado, contenido, tipo='application/json; charset=utf-8'):
            cuerpo = contenido if isinstance(contenido, bytes) else json.dumps(contenido, ensure_ascii=False).encode()
            self.send_response(estado)
            self.send_header('Content-Type', tipo)
            self.send_header('Content-Length', str(len(cuerpo)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(cuerpo)

        def do_GET(self):
            if self.path == '/':
                self.responder(200, (Path(__file__).parent / 'web.html').read_bytes(), 'text/html; charset=utf-8')
            elif self.path == '/api/estado':
                self.atender('estado', {})
            else:
                self.responder(404, {'error': 'Recurso no encontrado'})

        def do_POST(self):
            if not self.path.startswith('/api/'):
                return self.responder(404, {'error': 'Recurso no encontrado'})
            origen = self.headers.get('Origin')
            if origen and origen != 'http://' + self.headers.get('Host', ''):
                return self.responder(403, {'error': 'Origen no permitido'})
            try:
                longitud = int(self.headers.get('Content-Length', '0'))
                if not 0 < longitud <= 16384 or self.headers.get_content_type() != 'application/json':
                    raise ValueError('Solicitud inválida o demasiado grande')
                datos = json.loads(self.rfile.read(longitud))
                if not isinstance(datos, dict):
                    raise ValueError('Se esperaba un objeto JSON')
            except (ValueError, UnicodeError) as error:
                return self.responder(400, {'error': str(error)})
            self.atender(self.path[5:], datos)

        def atender(self, accion, datos):
            try:
                self.responder(200, sistema.operar(accion, datos))
            except (ValueError, KeyError, TypeError) as error:
                self.responder(400, {'error': str(error)})
            except OSError:
                self.responder(503, {'error': 'No se pudo guardar. La operación fue revertida; revise el disco y reintente'})
            except Exception:
                self.log_error('Error interno en %s', accion)
                self.responder(500, {'error': 'Error interno; la operación no se confirmó'})

    servidor = ThreadingHTTPServer((host, puerto), Solicitud)
    servidor.sistema = sistema
    return servidor


if __name__ == '__main__':
    opciones = argparse.ArgumentParser(description=__doc__)
    opciones.add_argument('--host', default='127.0.0.1')
    opciones.add_argument('--port', type=int, default=8000)
    opciones.add_argument('--datos', default=None)
    args = opciones.parse_args()
    servidor = crear_servidor(args.host, args.port, args.datos)
    print(f'Servidor iniciado. Abra http://localhost:{servidor.server_port}')
    print('Para compartir: use --host 0.0.0.0 y la IP del equipo. Ctrl+C para detener.')
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
