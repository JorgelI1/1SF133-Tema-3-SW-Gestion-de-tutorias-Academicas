# Sistema de Gestión de Tutorías Académicas (UTP)

Proyecto de la asignatura **Ingeniería Web** (Tema 3 · Grupo 1SF133 · Universidad Tecnológica de Panamá - FISC).

Este repositorio contiene tanto el **prototipo inicial** de validación de flujos como los archivos del **frontend estático** y la **versión de producción** (`sistema-tutorias/`).

## Enlaces del proyecto

- **Aplicación en producción (PHP + MySQL):** https://php-jojell.wasmer.app/
- **Frontend estático (Fase 3 · GitHub Pages):** https://jorgeli1.github.io/1SF133-Tema-3-SW-Gestion-de-tutorias-Academicas/
- **Prototipo interactivo (Fase 2 · GitHub Pages):** https://jorgeli1.github.io/1SF133-Tema-3-SW-Gestion-de-tutorias-Academicas/prototipo/

## Estructura del repositorio

- **`sistema-tutorias/`** *(Versión de producción - Fase 4)*: Aplicación web completa desarrollada en **PHP 8.1+** y **MySQL 8 / MariaDB** (22 tablas). Implementa autenticación real con contraseñas cifradas (`bcrypt`), sesiones, protección CSRF, control de acceso por rol y validación en servidor de todas las reglas de negocio.
- **`Fase3-Frontend/`** *(Frontend estático - Fase 3)*: Implementación de las 58 pantallas en HTML5 semántico, hoja de estilos modular propia (`estilos.css`) y JavaScript nativo (`app.js`) con diseño *responsive* y accesibilidad WCAG 2.1 AA.
- **`Prototipo-Gestion-de-tutorias-academicas/`** *(Prototipo - Fase 2)*: Prototipo inicial de una sola página construido con Tailwind CSS (CDN) y JavaScript para validar la navegación y los flujos de usuario.
- **`herramientas/`**: Scripts auxiliares en Python para generar la versión estática (`exportar_fase3.py`) y ejecutar pruebas automatizadas de flujos (`prueba_flujos.py`).

## Cuentas de prueba

Para recorrer la aplicación en producción (`https://php-jojell.wasmer.app/`) o en entorno local, entra por **Iniciar sesión** con cualquiera de las siguientes cuentas (contraseña de todas: **`tutoria123`**; en el prototipo legado de la Fase 2 la contraseña es `123`):

| Cuenta | Rol | Estado |
|---|---|---|
| `estudiante@utp.ac.pa` | Estudiante (Ana Morales) | Activa |
| `estudiante2@utp.ac.pa` | Estudiante (Luis González) | Activa |
| `tutor@utp.ac.pa` | Tutor (Juan Castillo) | Aprobado |
| `tutor3@utp.ac.pa` | Tutora (Laura Méndez) | Aprobada |
| `coord@utp.ac.pa` | Coordinadora (Martha Quintero) | Activa |
| `admin@utp.ac.pa` | Administradora (Rosa Herrera) | Activa |
| `tutor2@utp.ac.pa` | Tutor (Pedro Saavedra) | Suspendido (no puede entrar) |
| `nuevo@utp.ac.pa` | Trabajador (Carlos Núñez) | Sin rol asignado (no puede entrar) |

## Secciones por rol

- **Público:** Inicio · ¿Cómo funciona? · Noticias y eventos · Acerca de · Preguntas frecuentes · Contacto · Iniciar sesión · Crear cuenta · Recuperar contraseña
- **Estudiante:** Inicio · Buscar tutorías · Mis solicitudes · Historial (valorar) · Encuestas · Eventos · Mi perfil · Notificaciones
- **Tutor:** Inicio · Solicitudes · Mi agenda · Disponibilidad · Historial · Mi perfil · Notificaciones
- **Coordinador:** Inicio · Reportes · Gestión de tutores · Reservas · Comunicados · Encuestas · Eventos · Mi perfil · Notificaciones
- **Administrador:** Inicio · Usuarios · Roles · Catálogos · Parámetros · Bitácoras · Mi perfil · Notificaciones

## Instalación local (Entorno XAMPP)

1. Copiar la carpeta `sistema-tutorias/` dentro de `C:\xampp\htdocs\`.
2. Iniciar **Apache** y **MySQL** en XAMPP (PHP 8.1 o superior).
3. Importar el esquema y los datos iniciales desde `sistema-tutorias/database/tutorias_utp.sql` en `http://localhost/phpmyadmin`.
4. Si MySQL tiene contraseña o la carpeta se aloja con otro nombre, actualizar las constantes de conexión y `URL_BASE` en `sistema-tutorias/includes/config.php`.
5. Abrir `http://localhost/sistema-tutorias/` en el navegador.
