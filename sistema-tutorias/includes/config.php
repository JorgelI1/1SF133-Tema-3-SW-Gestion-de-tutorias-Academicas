<?php
// Datos de conexión a MySQL en Wasmer
define('DB_HOST', getenv('DB_HOST') ?: 'db.fr-roub1.bengt.wasmernet.com');
define('DB_PUERTO', (int)(getenv('DB_PORT') ?: 20184));
define('DB_NOMBRE', getenv('DB_NAME') ?: 'db_c2764fe6');
define('DB_USUARIO', getenv('DB_USERNAME') ?: 'user_5a3c622a');
define('DB_CLAVE', getenv('DB_PASSWORD') ?: 'pw_A0XDf7E5BWyGAS36qK9EjeoasYCXr1mI');

// En Wasmer la aplicación corre en la raíz del dominio (php-jojell.wasmer.app)
define('URL_BASE', '');

// Se mantiene en true porque no hay servidor SMTP configurado
define('MODO_LOCAL', true);

define('NOMBRE_SISTEMA', 'UTP Tutorías');

date_default_timezone_set('America/Panama');