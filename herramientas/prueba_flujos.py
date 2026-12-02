"""Prueba de punta a punta de los flujos del sistema (Fase 4).
Antes de correrla: importar database/tutorias_utp.sql (datos limpios) y levantar
  php -S 127.0.0.1:8080   desde la carpeta que contiene sistema-tutorias.
Uso: python herramientas/prueba_flujos.py
"""
import re, sys, html, http.cookiejar, urllib.request, urllib.parse

BASE = 'http://127.0.0.1:8080/sistema-tutorias/'
resultados = []

class Cliente:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.url = None
    def get(self, ruta):
        r = self.op.open(BASE + ruta)
        self.url = r.geturl()
        self.html = r.read().decode('utf-8')
        self.codigo = r.status
        return self.html
    def csrf(self):
        m = re.search(r'name="csrf" value="([0-9a-f]+)"', self.html)
        return m.group(1) if m else ''
    def post(self, ruta, datos, csrf=True):
        if csrf:
            datos = dict(datos, csrf=self.csrf())
        cuerpo = urllib.parse.urlencode(datos, doseq=True).encode()
        try:
            r = self.op.open(BASE + ruta, cuerpo)
            self.codigo = r.status
        except urllib.error.HTTPError as e:
            r = e; self.codigo = e.code
        self.url = r.geturl()
        self.html = r.read().decode('utf-8')
        return self.html
    def avisos(self):
        return [html.unescape(re.sub('<[^>]+>', '', m)).strip() for m in re.findall(r'class="aviso aviso-\w+"[^>]*>.*?<p>(.*?)</p>', self.html, re.S)]

def check(nombre, cond, extra=''):
    resultados.append((cond, nombre, extra))
    print(('OK   ' if cond else 'FALLA') + ' ' + nombre + ('' if cond else '  -> ' + extra))

def errores_php(h):
    return re.findall(r'(Fatal error|Warning|Notice|Deprecated|Uncaught)[^<]{0,200}', h)

def entrar(correo, clave='tutoria123'):
    c = Cliente()
    c.get('login.php')
    c.post('login.php', {'correo': correo, 'contrasena': clave})
    return c

paginas = {
    'estudiante@utp.ac.pa': ['estudiante/inicio.php', 'estudiante/buscar.php', 'estudiante/buscar.php?modalidad=Virtual', 'estudiante/solicitudes.php', 'estudiante/historial.php', 'estudiante/encuestas.php', 'estudiante/encuestas.php?id=1', 'estudiante/eventos.php', 'estudiante/tutoria.php?id=108', 'perfil.php', 'notificaciones.php'],
    'tutor@utp.ac.pa': ['tutor/inicio.php', 'tutor/solicitudes.php', 'tutor/agenda.php', 'tutor/disponibilidad.php', 'tutor/historial.php', 'perfil.php'],
    'coord@utp.ac.pa': ['coordinador/inicio.php', 'coordinador/reportes.php', 'coordinador/tutores.php', 'coordinador/tutores.php?materias=3', 'coordinador/reservas.php', 'coordinador/reservas.php?estado=confirmada', 'coordinador/comunicados.php', 'coordinador/encuestas.php', 'coordinador/encuestas.php?resultados=1', 'coordinador/eventos.php', 'perfil.php'],
    'admin@utp.ac.pa': ['admin/inicio.php', 'admin/usuarios.php', 'admin/usuarios.php?editar=3', 'admin/roles.php', 'admin/catalogos.php', 'admin/parametros.php', 'admin/bitacora.php', 'perfil.php'],
}

# 1. Todas las páginas de cada rol cargan sin errores de PHP
for correo, lista in paginas.items():
    c = entrar(correo)
    check(f'login {correo}', 'login.php' not in c.url, c.url)
    for p in lista:
        h = c.get(p)
        errs = errores_php(h)
        check(f'  {p}', c.codigo == 200 and not errs and '<h1>' in h, str(errs)[:200])

# 2. Acceso entre roles: el estudiante no puede abrir páginas del administrador
c = entrar('estudiante@utp.ac.pa')
try:
    c.get('admin/usuarios.php'); cod = c.codigo
except urllib.error.HTTPError as e:
    cod = e.code; c.html = e.read().decode()
check('estudiante -> admin/usuarios.php da 403', cod == 403 and 'No tienes permiso' in c.html, str(cod))

# 3. Sin sesión redirige al login
c = Cliente(); c.get('tutor/agenda.php')
check('sin sesión redirige a login', c.url.endswith('login.php'), c.url)

# 4. Cuentas que no deben entrar
for correo, texto in [('tutor2@utp.ac.pa', 'suspendida'), ('nuevo@utp.ac.pa', 'rol asignado')]:
    c = entrar(correo)
    check(f'{correo} no entra', 'login.php' in c.url and texto in c.html, c.url)

# 5. Flujo 1: solicitar tutoría (108 tiene cupo) y conflicto de duplicado
est = entrar('estudiante@utp.ac.pa')
est.get('estudiante/tutoria.php?id=108')
est.post('estudiante/tutoria.php?id=108', {'mensaje': 'Repasar integrales'})
check('Flujo 1: solicitud registrada', 'solicitudes.php' in est.url and any('Solicitud enviada' in a for a in est.avisos()), str(est.avisos()))
est.get('estudiante/buscar.php')
est.post('estudiante/tutoria.php?id=108', {})
check('Flujo 1: duplicado rechazado', any('Ya tienes una solicitud activa' in a for a in est.avisos()), str(est.avisos()))
# Máximo de solicitudes activas (ahora tiene 4: 201, 202, 203, nueva)
est.get('estudiante/buscar.php')
est.post('estudiante/tutoria.php?id=107', {})
check('Flujo 1: máximo de solicitudes activas', any('máximo de 4' in a for a in est.avisos()), str(est.avisos()))

# 6. Cancelación fuera de plazo (203 es mañana 8:00, < 24 h? depende de la hora) y dentro de plazo (201, en 4 días)
est.get('estudiante/solicitudes.php')
est.post('estudiante/solicitudes.php', {'id': 201})
check('Cancelación dentro de plazo', any('Tutoría cancelada' in a for a in est.avisos()), str(est.avisos()))
# Simular fuera de plazo con la 106 (mañana 8:00): menos de 24 h si ya pasó de las 8 a. m.
est.get('estudiante/solicitudes.php')
est.post('estudiante/solicitudes.php', {'id': 203})
check('Cancelación 203 responde con regla de plazo o cancela', bool(est.avisos()), str(est.avisos()))

# 7. CSRF: un POST sin token no hace nada
est.get('estudiante/solicitudes.php')
est.post('estudiante/solicitudes.php', {'id': 202}, csrf=False)
check('POST sin token CSRF se rechaza', any('expiró' in a for a in est.avisos()), str(est.avisos()))

# 8. Valorar tutoría realizada (206 sin valoración)
est.get('estudiante/historial.php')
est.post('estudiante/historial.php', {'id': 206, 'valoracion': 4, 'comentario': 'Bien explicado'})
check('Valoración guardada', any('Gracias por tu valoración' in a for a in est.avisos()), str(est.avisos()))

# 9. Flujo 2: el tutor acepta la nueva solicitud y rechaza otra sin motivo / con motivo
tu = entrar('tutor@utp.ac.pa')
h = tu.get('tutor/solicitudes.php')
ids = re.findall(r'name="id" value="(\d+)">\s*<input type="hidden" name="accion" value="aceptar"', h)
check('Tutor ve solicitudes pendientes', len(ids) >= 1, str(ids))
tu.post('tutor/solicitudes.php', {'id': ids[0], 'accion': 'aceptar'})
check('Flujo 2: aceptar', any('aceptada' in a for a in tu.avisos()), str(tu.avisos()))

# 10. Registrar resultado de la 209 (ayer) en la agenda
tu.get('tutor/agenda.php')
tu.post('tutor/agenda.php', {'id': 209, 'accion': 'resultado', 'asistencia': 'asistio', 'tema': ''})
check('Resultado sin tema se rechaza', any('tema' in a for a in tu.avisos()), str(tu.avisos()))
tu.post('tutor/agenda.php', {'id': 209, 'accion': 'resultado', 'asistencia': 'asistio', 'tema': 'Medidas de tendencia central'})
check('Resultado registrado', any('Resultado guardado' in a for a in tu.avisos()), str(tu.avisos()))
tu.post('tutor/agenda.php', {'id': 202, 'accion': 'impedimento', 'motivo': 'Cambio de fecha de mi parcial'})
check('Impedimento reportado', any('Impedimento reportado' in a for a in tu.avisos()), str(tu.avisos()))

# 11. Disponibilidad: publicar bloque y bloque cruzado
tu.get('tutor/disponibilidad.php')
import datetime
f = (datetime.date.today() + datetime.timedelta(days=9)).isoformat()
tu.post('tutor/disponibilidad.php', {'materia': 1, 'fecha': f, 'hora': '13:00', 'modalidad': 'Presencial', 'recinto': 1, 'cupo': 3})
check('Bloque publicado', any('publicado' in a for a in tu.avisos()), str(tu.avisos()) + str(re.findall(r'campo-error"[^>]*>([^<]+)', tu.html)))
tu.post('tutor/disponibilidad.php', {'materia': 1, 'fecha': f, 'hora': '13:30', 'modalidad': 'Presencial', 'recinto': 1, 'cupo': 3})
check('Bloque cruzado rechazado', 'se cruza' in tu.html, '')
tu.post('tutor/disponibilidad.php', {'materia': 1, 'fecha': f, 'hora': '15:00', 'modalidad': 'Virtual', 'recinto': 1, 'cupo': 3})
check('Modalidad y recinto incoherentes rechazados', 'sala virtual' in tu.html, '')

# 12. Coordinador: reasignar la reserva con impedimento (202) a Laura (7)
co = entrar('coord@utp.ac.pa')
co.get('coordinador/reservas.php?impedimentos=1')
check('Coordinador ve impedimento', 'Cambio de fecha de mi parcial' in co.html, '')
co.post('coordinador/reservas.php', {'id': 202, 'accion': 'reasignar', 'tutor': 7, 'motivo': 'Impedimento del tutor'})
check('Reasignación', any('reasignada' in a for a in co.avisos()), str(co.avisos()))
# Suspender a Juan con reservas activas debe bloquearse
co.get('coordinador/tutores.php')
co.post('coordinador/tutores.php', {'id': 3, 'accion': 'suspender'})
check('No suspende tutor con reservas activas', any('reserva(s) activa(s)' in a for a in co.avisos()), str(co.avisos()))
# Reporte y CSV
h = co.get('coordinador/reportes.php')
check('Reporte con indicadores', 'Tasa de asistencia' in h, '')
h = co.get('coordinador/reportes.php?desde=2026-12-31&hasta=2026-01-01')
check('Reporte con fechas invertidas avisa', 'no puede ser posterior' in h, '')
r = co.op.open(BASE + 'coordinador/reportes.php?formato=csv')
csv = r.read().decode('utf-8-sig')
check('CSV exportado', r.headers.get('Content-Type', '').startswith('text/csv') and csv.startswith('Fecha;Hora'), csv[:80])
co.get('coordinador/comunicados.php')
co.post('coordinador/comunicados.php', {'titulo': 'Prueba de comunicado', 'cuerpo': 'Texto de prueba del comunicado.', 'audiencia': 'estudiantes'})
check('Comunicado publicado', any('Comunicado publicado' in a for a in co.avisos()), str(co.avisos()))

# 13. Administrador: registrar trabajador, asignar rol, regla del último admin
ad = entrar('admin@utp.ac.pa')
ad.get('admin/usuarios.php')
ad.post('admin/usuarios.php', {'accion': 'registrar', 'nombre': 'Elena', 'apellido': 'Ruiz', 'cedula': '8-555-1234', 'correo': 'elena.ruiz@utp.ac.pa'})
check('Trabajador registrado', any('Trabajador registrado' in a for a in ad.avisos()), str(ad.avisos()))
ad.post('admin/usuarios.php', {'accion': 'registrar', 'nombre': 'X', 'apellido': 'Y', 'cedula': '8-555-1234', 'correo': 'x@gmail.com'})
check('Registro inválido muestra errores', 'institucional' in ad.html and 'cédula' in ad.html, '')
uid = re.search(r"elena\.ruiz@utp\.ac\.pa", ad.get('admin/roles.php'))
nid = re.search(r'name="id" value="(\d+)">\s*<label class="visualmente-oculto" for="rol-\d+">Nuevo rol para Elena', ad.html).group(1)
ad.post('admin/roles.php', {'id': nid, 'rol': 'tutor'})
check('Rol asignado', any('actualizado a' in a for a in ad.avisos()), str(ad.avisos()))
ad.post('admin/roles.php', {'id': 1, 'rol': 'coordinador'})
check('No deja la plataforma sin administrador', any('al menos un administrador' in a for a in ad.avisos()), str(ad.avisos()))
ad.get('admin/catalogos.php')
ad.post('admin/catalogos.php', {'catalogo': 'materia', 'accion': 'agregar', 'nombre': 'Álgebra Lineal'})
check('Materia agregada', any('Registro agregado' in a for a in ad.avisos()), str(ad.avisos()))
ad.post('admin/catalogos.php', {'catalogo': 'materia', 'accion': 'alternar', 'id': 1})
check('No desactiva materia con tutorías futuras', any('programada' in a for a in ad.avisos()), str(ad.avisos()))
ad.get('admin/parametros.php')
ad.post('admin/parametros.php', {'plazo_cancelacion': 24, 'max_solicitudes': 0, 'duracion_sesion': 60})
check('Parámetro fuera de rango rechazado', 'entre 1 y 20' in ad.html, '')
h = ad.get('admin/bitacora.php?q=rol')
check('Bitácora registra cambio de rol', 'elena.ruiz@utp.ac.pa' in h, '')

# 14. Bloqueo tras 3 intentos fallidos
c = Cliente(); c.get('login.php')
for _ in range(3):
    c.post('login.php', {'correo': 'estudiante2@utp.ac.pa', 'contrasena': 'mala'})
check('Bloqueo tras 3 intentos', 'bloqueada' in c.html, '')
c.post('login.php', {'correo': 'estudiante2@utp.ac.pa', 'contrasena': 'tutoria123'})
check('Cuenta bloqueada no entra aunque la clave sea correcta', 'login.php' in c.url and 'bloqueada' in c.html, c.url)

# 15. Registro de estudiante y recuperación
c = Cliente(); c.get('registro.php')
c.post('registro.php', {'nombre': 'Sofía', 'apellido': 'Pérez', 'correo': 'sofia.perez@utp.ac.pa', 'carrera': 'Lic. en Ingeniería de Software', 'semestre': 1, 'contrasena': 'segura2026', 'repetir': 'segura2026'})
check('Registro de estudiante', 'estudiante/inicio.php' in c.url, c.url)
c = Cliente(); c.get('registro.php')
c.post('registro.php', {'nombre': 'A', 'apellido': 'B', 'correo': 'a@gmail.com', 'contrasena': '123', 'repetir': '123'})
check('Registro con correo externo y clave corta falla', 'institucional' in c.html and '8 caracteres' in c.html, '')
c = Cliente(); c.get('recuperar.php')
c.post('recuperar.php', {'correo': 'estudiante@utp.ac.pa'})
m = re.search(r'href="([^"]*restablecer\.php\?token=[0-9a-f]+)"', c.html)
check('Enlace de recuperación (modo local)', bool(m), str(c.avisos()))
if m:
    ruta = html.unescape(m.group(1)).split('/sistema-tutorias/')[1]
    c.get(ruta)
    c.post(ruta, {'token': ruta.split('token=')[1], 'contrasena': 'nuevaClave1', 'repetir': 'nuevaClave1'})
    check('Contraseña restablecida', any('Contraseña actualizada' in a for a in c.avisos()), str(c.avisos()))
    c2 = entrar('estudiante@utp.ac.pa', 'nuevaClave1')
    check('Entra con la nueva contraseña', 'estudiante/inicio.php' in c2.url, c2.url)

fallas = [r for r in resultados if not r[0]]
print(f'\n{len(resultados) - len(fallas)} de {len(resultados)} comprobaciones correctas')
sys.exit(1 if fallas else 0)
