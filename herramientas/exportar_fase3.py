"""Genera la versión estática (Fase 3) a partir de las mismas plantillas del sistema PHP.
Recorre cada página con una sesión por rol y guarda el HTML con enlaces relativos."""
import re, os, sys, shutil, posixpath, http.cookiejar, urllib.request, urllib.parse

BASE = 'http://127.0.0.1:8080'
PREF = '/sistema-tutorias/'
# Uso (con php -S 127.0.0.1:8080 corriendo y la base recién importada):
#   python herramientas/exportar_fase3.py sistema-tutorias Fase3-Frontend
ORIGEN = sys.argv[1]
DESTINO = sys.argv[2]

publicas = ['index.php', 'como-funciona.php', 'noticias.php', 'acerca.php', 'preguntas.php', 'contacto.php',
            'login.php', 'registro.php', 'recuperar.php']
roles = {
    'estudiante': ('estudiante@utp.ac.pa', ['estudiante/inicio.php', 'estudiante/buscar.php', 'estudiante/tutoria.php?id=108',
                   'estudiante/tutoria.php?id=101', 'estudiante/tutoria.php?id=104', 'estudiante/tutoria.php?id=107',
                   'estudiante/solicitudes.php', 'estudiante/historial.php', 'estudiante/encuestas.php', 'estudiante/encuestas.php?id=1',
                   'estudiante/eventos.php', 'perfil.php', 'notificaciones.php']),
    'tutor': ('tutor@utp.ac.pa', ['tutor/inicio.php', 'tutor/solicitudes.php', 'tutor/agenda.php', 'tutor/disponibilidad.php',
              'tutor/historial.php', 'perfil.php', 'notificaciones.php']),
    'coordinador': ('coord@utp.ac.pa', ['coordinador/inicio.php', 'coordinador/reportes.php', 'coordinador/tutores.php',
                    'coordinador/tutores.php?materias=3', 'coordinador/tutores.php?materias=5', 'coordinador/tutores.php?materias=7',
                    'coordinador/reservas.php', 'coordinador/comunicados.php', 'coordinador/encuestas.php',
                    'coordinador/encuestas.php?resultados=1', 'coordinador/eventos.php', 'perfil.php', 'notificaciones.php']),
    'admin': ('admin@utp.ac.pa', ['admin/inicio.php', 'admin/usuarios.php'] + [f'admin/usuarios.php?editar={i}' for i in range(1, 9)] +
              ['admin/roles.php', 'admin/catalogos.php', 'admin/parametros.php', 'admin/bitacora.php', 'perfil.php', 'notificaciones.php']),
}

def destino_de(ruta, rol):
    """'estudiante/tutoria.php?id=108' -> 'estudiante/tutoria-108.html'; perfil.php del rol -> '<rol>/perfil.html'"""
    camino, _, query = ruta.partition('?')
    if camino in ('perfil.php', 'notificaciones.php') and rol:
        camino = f'{rol}/{camino}'
    nombre = camino[:-4] if camino.endswith('.php') else camino
    if query:
        nombre += '-' + '-'.join(v for _, v in urllib.parse.parse_qsl(query))
    return nombre + '.html'

def abrir(op, ruta):
    return op.open(BASE + PREF + ruta).read().decode('utf-8')

def convertir(html, ruta_archivo, rol, conocidos):
    profundidad = ruta_archivo.count('/')
    raiz = '../' * profundidad

    def rel(objetivo):
        return posixpath.relpath(objetivo, posixpath.dirname(ruta_archivo) or '.')

    def reemplazar(m):
        atributo, url = m.group(1), m.group(2)
        if not url.startswith(PREF):
            return m.group(0)
        interna = url[len(PREF):].replace('&amp;', '&')
        camino = interna.split('?')[0]
        if camino.startswith('assets/'):
            return f'{atributo}="{raiz}{interna}"'
        if camino == 'salir.php':
            return f'{atributo}="{raiz}login.html"'
        archivo = destino_de(interna, rol)
        if archivo not in conocidos:
            archivo = destino_de(camino, rol)
        if archivo not in conocidos:
            archivo = 'index.html' if not rol else f'{rol}/inicio.html'
        return f'{atributo}="{rel(archivo)}"'

    html = re.sub(r'(href|src|action)="([^"]*)"', reemplazar, html)
    html = re.sub(r'\s*<input type="hidden" name="csrf" value="[0-9a-f]+">', '', html)
    html = re.sub(r'\s*<input type="hidden" name="volver" value="[^"]*">', '', html)
    html = html.replace('<html lang="es">', '<html lang="es" data-modo="estatico">', 1)
    html = html.replace('<title>', '<!-- Fase 3: versión estática del frontend (sin base de datos) -->\n    <title>', 1)
    return html

def guardar(ruta_archivo, html):
    destino = os.path.join(DESTINO, ruta_archivo)
    os.makedirs(os.path.dirname(destino) or DESTINO, exist_ok=True)
    with open(destino, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)

# Se borra lo generado antes, pero se conserva el README de la carpeta
os.makedirs(DESTINO, exist_ok=True)
for nombre in os.listdir(DESTINO):
    if nombre != 'README.md':
        ruta = os.path.join(DESTINO, nombre)
        shutil.rmtree(ruta) if os.path.isdir(ruta) else os.remove(ruta)
shutil.copytree(os.path.join(ORIGEN, 'assets'), os.path.join(DESTINO, 'assets'))

trabajos = [(None, None, p) for p in publicas]
for rol, (correo, paginas) in roles.items():
    trabajos += [(rol, correo, p) for p in paginas]
conocidos = {destino_de(p, rol) for rol, _, p in trabajos}

sesiones = {}
for rol, correo, ruta in trabajos:
    if rol not in sesiones:
        op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        if correo:
            h = abrir(op, 'login.php')
            token = re.search(r'name="csrf" value="([0-9a-f]+)"', h).group(1)
            op.open(BASE + PREF + 'login.php', urllib.parse.urlencode({'csrf': token, 'correo': correo, 'contrasena': 'tutoria123'}).encode()).read()
        sesiones[rol] = op
    archivo = destino_de(ruta, rol)
    guardar(archivo, convertir(abrir(sesiones[rol], ruta), archivo, rol, conocidos))
    print('ok', archivo)
print(len(trabajos), 'páginas')
