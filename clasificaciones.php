<?php
declare(strict_types=1);
require_once 'php/controladorClasificaciones.php';
$controlador = new ControladorClasificaciones();
$contenidoMain = $controlador->obtenerContenidoMain();
?>
<!DOCTYPE HTML>

<html lang="es">
<head>
    <!-- Datos que describen el documento -->
    <meta charset="UTF-8" />
    <title>LaVuelta2026: Clasificaciones</title>

    <link rel="shortcut icon" href="multimedia/favicon.ico" type="image/icon">

    <meta name="author" content="Pedro Menéndez Cerón" />
    <meta name="description" content="Documento clasificaciones del proyecto LaVuelta2026" />

    <meta name ="viewport" content ="width=device-width, initial-scale=1.0" />

    <!--Enlace a las hojas de estilo-->
    <link rel="stylesheet" type="text/css" href="estilo/estilo.css" />
    <link rel="stylesheet" type="text/css" href="estilo/layout.css" />

    <script src="js/menu.js" defer></script>
    <script src="js/buscador.js" defer></script>
</head>

<body>
   <header>
    <h1>
        <a href="index.html" title="Página inicial">LaVuelta2026</a>
    </h1>
    <button type="button" aria-label="Abrir menú de navegación" aria-expanded="false">☰</button>
    <nav>
        <a href="index.html" title="Página inicial">Inicio</a>
        <a href="ciclista.html" title="Información del ciclista">Ciclista</a>
        <a href="equipo.html" title="Información del equipo">Equipo</a>
        <a href="etapa.html" title="Información de la etapa">Etapa</a>
        <a href="meteorologia.html" title="Información de la meteorologia">Meteorologia</a>
        <a href="clasificaciones.php" title="Información de las clasificaciones" aria-current="page">Clasificaciones</a>
        <a href="juegos.html" title="Juegos de la pagina">Juegos</a>
        <a href="ayuda.html" title="Ayuda de la pagina">Ayuda</a>
    </nav>
   </header>
   <!--Herramientas-->
   <div>
        <search aria-label="Buscador">
            <label for="busqueda"><img alt="icono lupa" src="multimedia/buscador.png" width="16" height="16"/></label>
            <input type="search" id="busqueda" aria-label="Buscar" placeholder="Buscar..."/>
        </search>
        <a href="php/admin.php" title="Administración"><img alt="icono admin" src="multimedia/admin.png" width="16" height="16"/> Admin</a>
    </div>
   
   <nav aria-label="migas">
        <ol>
            <li><a href="index.html" title="Página inicial">Inicio</a></li>
            <li> | </li>
            <li>Clasificaciones</li>
        </ol>
   </nav>
   <main>
        <?= $contenidoMain ?>
   </main>
    

    <footer>
        <p>Pedro Menéndez Cerón</p>
        <address><a href="mailto:UO307004@uniovi.es">UO307004@uniovi.es</a></address>
    </footer>
</body>
</html>