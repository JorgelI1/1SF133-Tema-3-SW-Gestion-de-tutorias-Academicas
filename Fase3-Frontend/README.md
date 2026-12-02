# Fase 3 · Frontend y diseño responsive

Primera versión implementada de la interfaz (HTML, CSS y JavaScript) del Sistema de Gestión de Tutorías.

- Se abre directamente en el navegador: no necesita servidor ni base de datos.
- La navegación funciona completa: sitio público, acceso y las secciones de los cuatro roles.
- Los formularios validan los campos en el navegador, pero todavía no guardan nada:
  al enviarlos aparece un aviso. La conexión con PHP y MySQL está en `../sistema-tutorias` (Fase 4).

## Cómo recorrerla

1. Abrir `index.html`.
2. Entrar por **Iniciar sesión** y tocar una de las cuentas de prueba (Estudiante, Tutor, Coordinador o Administrador).
3. El botón **Iniciar sesión** lleva al panel de ese rol.

## Archivos

- `assets/css/estilos.css`: hoja de estilos propia (paleta, componentes y media queries).
- `assets/js/app.js`: menú móvil, panel de notificaciones, diálogos, validación y tablas apilables en celular.
- Una carpeta por rol: `estudiante/`, `tutor/`, `coordinador/`, `admin/`.

Las páginas se generan con `herramientas/exportar_fase3.py` a partir de las mismas plantillas que usa la versión PHP,
por eso las dos versiones se ven igual.
