# Prototipo – Sistema de Gestión de Tutorías Académicas (UTP)

Prototipo interactivo de la Fase 2 (Ingeniería Web · Tema 3 · Grupo 1SF133).

**Prototipo en línea:** https://jorgeli1.github.io/Prototipo-Gestion-de-tutorias-academicas/

## Cómo usarlo

Abre `index.html` en el navegador (necesita internet para Tailwind, la fuente Inter y los íconos).
Entra desde "Iniciar sesión" con una cuenta de prueba (contraseña de todas: `123`):

| Cuenta | Rol |
|---|---|
| estudiante@utp.ac.pa | Estudiante |
| tutor@utp.ac.pa | Tutor |
| coord@utp.ac.pa | Coordinador |
| admin@utp.ac.pa | Administrador |
| tutor2@utp.ac.pa | Tutor suspendido (no puede entrar) |
| nuevo@utp.ac.pa | Sin rol asignado (no puede entrar) |

Los cambios se guardan en el navegador. El botón **"Restablecer datos de prueba"** (abajo en el menú lateral) vuelve al estado inicial.

## Secciones por rol

- **Público:** Inicio · ¿Cómo funciona? · Noticias y eventos · Acerca de · Preguntas frecuentes · Contacto · Iniciar sesión · Crear cuenta · Recuperar contraseña
- **Estudiante:** Inicio · Buscar tutorías · Mis solicitudes · Historial (valorar) · Encuestas · Eventos · Mi perfil
- **Tutor:** Inicio · Solicitudes · Mi agenda · Disponibilidad · Historial · Mi perfil
- **Coordinador:** Inicio · Reportes · Gestión de tutores · Reservas · Comunicados · Encuestas · Eventos · Mi perfil
- **Administrador:** Inicio · Usuarios · Roles · Catálogos · Parámetros · Bitácoras · Mi perfil

## Tecnologías

HTML5 · Tailwind CSS · JavaScript (sin frameworks) · Phosphor Icons.

> Prototipo de validación de flujos y navegación: no tiene base de datos de producción, autenticación en servidor ni medidas de seguridad definitivas.
