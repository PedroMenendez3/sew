<?php
/*
 * Clase GestorBaseDatos - Capa de Modelo y Persistencia (LaVuelta2026)
 * 
 * Gestiona la conexión con el servidor MySQL, la creación y mantenimiento de la
 * base de datos en Tercera Forma Normal (3FN), la importación de datos desde
 * ficheros heterogéneos (SQL, CSV, JSON y XML), la extracción web mediante scraping
 * y las consultas SQL necesarias para generar las clasificaciones oficiales de LaVuelta 2026.
 *
 * v1 - Jaime Solís Martínez 
 * v2 - B. Cristina Pelayo García-Bustelo
 */

declare(strict_types=1);
require_once 'scraper.php';

class GestorBaseDatos
{
    /* URL base que contiene las clasificaciones para usar en el scraper */
    private string $urlBaseEtapa = "https://www.lavuelta.es/es/clasificaciones/etapa-";

    private string $server;
    private string $username;
    private string $password;
    private string $database;

    public function __construct()
    {
        $this->server = "localhost";
        $this->username = "DBUSERSEW";
        $this->password = "DBPSWDSEW";
        $this->database = "lavuelta2026";
    }
    
    /* Establece una conexión con el servidor de bases de datos MySQL */
    private function conectarServidor(): mysqli
    {
        try {
            return new mysqli($this->server, $this->username, $this->password);
        } catch (mysqli_sql_exception $e) {
            throw new Exception("No se pudo conectar con el servidor de base de datos: " . $e->getMessage());
        }
    }   

    /* Establece una conexión con la base de datos */
    private function conectarBaseDatos(): mysqli
    {
        try {
            $conexion = new mysqli($this->server, $this->username, $this->password, $this->database);
            $conexion->set_charset("utf8mb4"); /* Codificación de caracteres para nombres con tildes */
            return $conexion;
        } catch (mysqli_sql_exception $e) {
            throw new Exception("No se pudo conectar con la base de datos '{$this->database}': " . $e->getMessage());
        }
    }

    /* Lee y valida el contenido de un archivo .sql ubicado en la carpeta scripts-SQL */
    private function leerScriptSQL(string $nombreScript): string
    {
        $ruta = __DIR__ . "/scripts-SQL/" . $nombreScript;

        if (!file_exists($ruta)) {
            throw new Exception("No se encuentra el archivo '$ruta'.");
        }

        $contenido = file_get_contents($ruta);
        if ($contenido === false) {
            throw new Exception("No se pudo leer el contenido de '$ruta'.");
        }

        return $contenido;
    }

    public function crearBaseDatos(): string
    {
        mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
        $db = null;
        try{
            $cadenaSQL = $this->leerScriptSQL("crearBD-Lavuelta2026.sql");
            $db = $this->conectarServidor();

            $db->multi_query($cadenaSQL);
            while($db->more_results()){
                $db->next_result();
            }

            return "Base de datos creada con exito";
        } catch (mysqli_sql_exception $e){
            return "Error MySQL: ".$e->getMessage();
        } catch (Exception $e) {
            return "Error general: ".$e->getMessage();
        } finally {
            if($db !== null){
                $db->close();
            }
        }
    }

    
    public function borrarBaseDatos(): string
    {
        mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
        $db = null;

        try{
            $cadenaSQL = $this->leerScriptSQL("borrarBD-Lavuelta2026.sql");
            $db = $this->conectarServidor();
            
            $db->multi_query($cadenaSQL);
            while($db->more_results()){
                $db->next_result();
            }

            return "Base de datos '{$this->database}' eliminada correctamente";
        } catch (mysqli_sql_exception $e){
            return "Error MySQL al borrar la base de datos: ".$e->getMessage();
        } catch (Exception $e) {
            return "Error general al borrar la base de datos: ".$e->getMessage();
        } finally {
            if($db !== null){
                $db->close();
            }
        }
    }
    
    
    public function inicializarBaseDatos(): string
    {
        mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
        $db = null;

        try{
            $cadenaSQL = $this->leerScriptSQL("reinicializarBD-Lavuelta2026.sql");
            $db = $this->conectarServidor();
            
            $db->multi_query($cadenaSQL);
            while($db->more_results()){
                $db->next_result();
            }

            $db->query("SET FOREIGN_KEY_CHECKS = 1;");
            return "Base de datos '{$this->database}' reinicializada correctamente";
        
            } catch (mysqli_sql_exception $e){
            return "Error MySQL al reinicializar la base de datos: ".$e->getMessage();
        } catch (Exception $e) {
            return "Error general al reinicializar la base de datos: ".$e->getMessage();
        } finally {
            if($db !== null){
                $db->query("SET FOREIGN_KEY_CHECKS = 1;");
                $db->close();
            }
        }
    }
    
    public function cargarCSV(): string
    {
        mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
        $db = null;
        $archivo = null;
        $stmt = null;

        try{
            $rutaCSV = __DIR__."/etapas.csv";
            if(!file_exists($rutaCSV)){
                throw new Exception("No se encuentra el archivo '$rutaCSV'.");
            }

            $sql = $this->leerScriptSQL("insertarEtapa.sql");
            $db = $this->conectarBaseDatos();
            $stmt = $db->prepare($sql);
            
            $archivo = fopen($rutaCSV, "r");
            if($archivo === false){
                throw new Exception("No se pudo abrir el archivo 'etapas.csv'.");
            }

            //Descarta la primera fila de cabeceras
            fgetcsv($archivo, 0, ";", '"', "");

            $insertadas = 0;
            while(($datos = fgetcsv($archivo, 0, ";", '"', "")) !== false){
                if(count($datos) < 5){
                    continue;
                }

                $etapa = (int) trim($datos[0]);
                $fecha = trim($datos[1]);
                $salida = trim($datos[2]);
                $llegada = trim($datos[3]);
                $kilometros = (float) str_replace(",", ".", trim($datos[4]));

                $stmt->bind_param("isssd", $etapa, $fecha, $salida, $llegada, $kilometros);
                $stmt->execute();
                $insertadas++;
            }
            return "Se han cargado $insertadas etapa correctamente desde 'etapas.csv'.";
        } catch (mysqli_sql_exception $e){
            return "Error MySQL al cargar CSV: ".$e->getMessage();
        } catch (Exception $e) {
            return "Error general al cargar CSV: ".$e->getMessage();
        } finally {
            if($stmt !== null){
                $stmt->close();
            }
            if($archivo !== null && $archivo !== false){
                fclose($archivo);
            }
            if($db !== null){
                $db->close();
            }
        }
    }

    public function cargarJSON(): string
    {
        mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
        $db = null;
        $stmtEquipo = null;
        $stmtCorredor = null;

        try {
            $rutaJSON = __DIR__ . "/../js/lavuelta.json";
            if (!file_exists($rutaJSON)) {
                throw new Exception("No se encuentra el archivo '$rutaJSON'.");
            }

            $contenido = file_get_contents($rutaJSON);
            if ($contenido === false) {
                throw new Exception("No se pudo leer el archivo 'lavuelta.json'.");
            }

            $datos = json_decode($contenido, true);
            if ($datos == null) {
                throw new Exception("Error al decodificar el JSON: " . json_last_error_msg());
            }

            $sqlEquipo = $this->leerScriptSQL("insertarEquipo.sql");
            $sqlCorredor = $this->leerScriptSQL("insertarCorredor.sql");

            $db = $this->conectarBaseDatos();
            $stmtEquipo = $db->prepare($sqlEquipo);
            $stmtCorredor = $db->prepare($sqlCorredor);

            $listaEquipos = $datos["equipos"];
            $idEquipo = 1;
            $corredoresInsertados = 0;

            foreach ($listaEquipos as $equipo) {
                $codigoUci = trim($equipo["codigo_uci"]);
                $nombreEquipo = trim($equipo["nombre"]);

                $stmtEquipo->bind_param("iss", $idEquipo, $codigoUci, $nombreEquipo);
                $stmtEquipo->execute();

                $corredores = $equipo["corredores"];
                foreach ($corredores as $corredor) {
                    $dorsal = (int) ($corredor["dorsal"]);
                    $nombreCorredor = trim($corredor["nombre"]." ".$corredor["apellidos"]);
                    $nacionalidad = trim($corredor["nacionalidad_codigo"]);

                    $stmtCorredor->bind_param("issi", $dorsal, $nombreCorredor, $nacionalidad, $idEquipo);
                    $stmtCorredor->execute();
                    $corredoresInsertados++;
                }

                $idEquipo++;
            }

            $equiposInsertados = $idEquipo - 1;

            return "Se han cargado $equiposInsertados equipos y $corredoresInsertados corredores desde 'lavuelta.json'.";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al cargar JSON: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al cargar JSON: " . $e->getMessage();
        } finally {
            if ($stmtCorredor !== null) {
                $stmtCorredor->close();
            }
            if ($stmtEquipo !== null) {
                $stmtEquipo->close();
            }
            if ($db !== null) {
                $db->close();
            }
        }
    }

    public function cargarXML(): string
    {
        mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
        $db = null;
        $stmt = null;

        try {
            $rutaXML = __DIR__ . "/abandonos.xml";
            if (!file_exists($rutaXML)) {
                throw new Exception("No se encuentra el archivo '$rutaXML'.");
            }

            $contenido = file_get_contents($rutaXML);
            if ($contenido === false) {
                throw new Exception("No se pudo leer el archivo 'abandonos.xml'.");
            }

            $xml = new SimpleXMLElement($contenido);

            $sql = $this->leerScriptSQL("insertarAbandono.sql");
            $db = $this->conectarBaseDatos();
            $stmt = $db->prepare($sql);

            $abandonosInsertados = 0;

            foreach ($xml->etapa as $etapaNodo) {
                $numEtapa = (int) $etapaNodo["numero"];

                foreach ($etapaNodo->abandono as $abandonoNodo) {
                    $dorsal = (int) $abandonoNodo["dorsal"];
                    $motivo = trim((string) $abandonoNodo);

                    $stmt->bind_param("iis", $dorsal, $numEtapa, $motivo);
                    $stmt->execute();
                    $abandonosInsertados++;
                }
            }

            return "Se han cargado $abandonosInsertados abandonos correctamente desde 'abandonos.xml'.";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al cargar XML: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al cargar XML: " . $e->getMessage();
        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }
            if ($db !== null) {
                $db->close();
            }
        }
    }

    private function descargarDatosEtapa(int $numEtapa): array
    {
        if ($numEtapa === 21) {
            $archivo = null;
            $corredores = [];

            try {
                $rutaCSV = __DIR__ . "/etapa21.csv";
                if (!file_exists($rutaCSV)) {
                    throw new Exception("No se encuentra el archivo '$rutaCSV'.");
                }

                $archivo = fopen($rutaCSV, "r");
                if ($archivo === false) {
                    throw new Exception("No se pudo abrir el archivo 'etapa21.csv'.");
                }

                // Descarta la primera fila de cabeceras
                fgetcsv($archivo, 0, ";", '"', "");

                while (($datos = fgetcsv($archivo, 0, ";", '"', "")) !== false) {
                    if (count($datos) < 8) {
                        continue;
                    }

                    $corredores[] = new Corredor(
                        trim($datos[0]), // puesto
                        trim($datos[1]), // corredor
                        trim($datos[2]), // dorsal
                        trim($datos[3]), // equipo
                        trim($datos[4]), // tiempo
                        trim($datos[5]), // diferencia
                        trim($datos[6]), // bonificacion
                        trim($datos[7])  // penalizacion
                    );
                }

                return $corredores;
            } catch (Exception $e) {
                throw new Exception("Error al leer 'etapa21.csv': " . $e->getMessage());
            } finally {
                if ($archivo !== null && $archivo !== false) {
                    fclose($archivo);
                }
            }
        }

        $url = $this->urlBaseEtapa.$numEtapa;
        $scrapper = new ScraperVuelta($url);
        return $scrapper->procesar();
    }
    
    
    public function obtenerClasificacionEtapas(int $etapa): string
    {
        set_time_limit(0);
        mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
        $db = null;
        $stmt = null;

        try {
            $sqlVaciar = $this->leerScriptSQL("vaciarClasificacionEtapa.sql");
            $sqlInsertar = $this->leerScriptSQL("insertarClasificacionEtapa.sql");

            $db = $this->conectarBaseDatos();

            // Vacía las clasificaciones previas antes de volver a cargar
            $db->multi_query($sqlVaciar);
            while ($db->more_results()) {
                $db->next_result();
            }

            $stmt = $db->prepare($sqlInsertar);
            $registrosInsertados = 0;

            for ($numEtapa = 1; $numEtapa <= $etapa; $numEtapa++) {
                $corredores = $this->descargarDatosEtapa($numEtapa);

                foreach ($corredores as $corredor) {
                    $dorsal = (int) $corredor->dorsal;
                    $posicion = (int) $corredor->puesto;

                    // Omite registros ficticios (ej. etapa 3 sin datos con dorsal '0') o corredores sin puesto numérico
                    if ($dorsal <= 0 || $posicion <= 0) {
                        continue;
                    }

                    $tiempoSegundos = $this->tiempoEnSegundos($corredor->tiempo);
                    $bonificacionSegundos = $this->tiempoEnSegundos($corredor->bonificacion);
                    $penalizacionSegundos = $this->tiempoEnSegundos($corredor->penalizacion);

                    $stmt->bind_param(
                        "iiiiii",
                        $numEtapa,
                        $dorsal,
                        $posicion,
                        $tiempoSegundos,
                        $bonificacionSegundos,
                        $penalizacionSegundos
                    );
                    $stmt->execute();
                    $registrosInsertados++;
                }
            }

            return "Se han cargado las clasificaciones hasta la etapa $etapa ($registrosInsertados registros).";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al obtener clasificaciones: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al obtener clasificaciones: " . $e->getMessage();
        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }
            if ($db !== null) {
                $db->close();
            }
        }
    }
    
    
    public function obtenerDatosClasificaciones(): array
    {
        mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
        $db = null;

        try {
            $sqlUltima = $this->leerScriptSQL("consultarUltimaEtapa.sql");
            $db = $this->conectarBaseDatos();

            $resultado = $db->query($sqlUltima);
            $ultimaEtapa = 0;

            if ($resultado->num_rows > 0) {
                $fila = $resultado->fetch_assoc();
                $ultimaEtapa = (int) ($fila["ultima"] ?? 0);
            }

            $resultado->free();

            if ($ultimaEtapa === 0) {
                return [
                    'etapaActual' => 0,
                    'infoEtapa'   => '',
                    'etapa'       => [],
                    'general'     => [],
                    'equipos'     => []
                ];
            }

            return [
                'etapaActual' => $ultimaEtapa,
                'infoEtapa'   => $this->obtenerInfoEtapa($db, $ultimaEtapa),
                'etapa'       => $this->obtenerClasificacionEtapaIndividual($db, $ultimaEtapa),
                'general'     => $this->obtenerClasificacionGeneral($db, $ultimaEtapa),
                'equipos'     => $this->obtenerClasificacionEquipos($db, $ultimaEtapa)
            ];
        } catch (mysqli_sql_exception $e) {
            throw new Exception("Error de base de datos: " . $e->getMessage());
        } catch (Exception $e) {
            throw new Exception("Error general: " . $e->getMessage());
        } finally {
            if ($db !== null) {
                $db->close();
            }
        }
    }

    
    private function obtenerInfoEtapa(mysqli $conexion, int $etapa): string
    {
        $sql = $this->leerScriptSQL("consultarInfoEtapa.sql");
        $consultaPre = $conexion->prepare($sql);
        $consultaPre->bind_param("i", $etapa);
        $consultaPre->execute();

        $resultado = $consultaPre->get_result();
        $infoEtapa = "";

        if($resultado->num_rows > 0){
            $fila = $resultado->fetch_assoc();
            $fechaFormateada = date("d/m/Y", strtotime($fila["fecha"]));
            $infoEtapa = $fila["salida"]." > ".$fila["llegada"] . " - " . $fechaFormateada;
        }

        $resultado->free();
        $consultaPre->close();

        return $infoEtapa;
    }

   
    private function obtenerClasificacionEtapaIndividual(mysqli $conexion, int $etapa): array
    {
        $sql = $this->leerScriptSQL("consultarClasificacionEtapa.sql");
        $consultaPre = $conexion->prepare($sql);
        $consultaPre->bind_param("i", $etapa);
        $consultaPre->execute();

        $resultado = $consultaPre->get_result();
        $clasificacion = [];

        if($resultado->num_rows > 0){
            while($fila = $resultado->fetch_assoc()){
                $clasificacion[] = [
                    'posicion' => (int) $fila["posicion"],
                    'dorsal' => (int) $fila["dorsal"],
                    'ciclista' =>  $fila["ciclista"],
                    'nacionalidad' =>  $fila["nacionalidad"],
                    'equipo' =>  $fila["equipo"],
                    'tiempo' =>  $fila["tiempo"],
                ];
            }
           
        }

        $resultado->free();
        $consultaPre->close();

        return $clasificacion;
    }

    private function obtenerClasificacionGeneral(mysqli $conexion, int $hastaEtapa): array
    {
        $sql = $this->leerScriptSQL("consultarClasificacionGeneral.sql");
        $consultaPre = $conexion->prepare($sql);
        $consultaPre->bind_param("ii", $hastaEtapa, $hastaEtapa);
        $consultaPre->execute();

        $resultado = $consultaPre->get_result();
        $clasificacion = [];

        if($resultado->num_rows > 0){
            $posicion = 1;
            while($fila = $resultado->fetch_assoc()){
                $clasificacion[] = [
                    'posicion' => $posicion++,
                    'dorsal' => (int) $fila["dorsal"],
                    'ciclista' =>  $fila["ciclista"],
                    'nacionalidad' =>  $fila["nacionalidad"],
                    'equipo' =>  $fila["equipo"],
                    'tiempo' =>  $fila["tiempo_total"],
                ];
            }
           
        }

        $resultado->free();
        $consultaPre->close();

        return $clasificacion;
    }

    
    private function obtenerClasificacionEquipos(mysqli $conexion, int $hastaEtapa): array
    {
        $sql = $this->leerScriptSQL("consultarClasificacionEquipos.sql");
        $consultaPre = $conexion->prepare($sql);
        $consultaPre->bind_param("i", $hastaEtapa);
        $consultaPre->execute();

        $resultado = $consultaPre->get_result();
        $tiemposPorEtapaYEquipo = [];
        $datosEquipos = [];

        if ($resultado->num_rows > 0) {
            while ($fila = $resultado->fetch_assoc()) {
                $etapa = (int) $fila["etapa"];
                $idEquipo = (int) $fila["id_equipo"];

                $tiemposPorEtapaYEquipo[$etapa][$idEquipo][] = (int) $fila["tiempo_segundos"];
                $datosEquipos[$idEquipo] = [
                    'codigo_uci' => $fila["codigo_uci"],
                    'equipo'     => $fila["equipo"]
                ];
            }
        }

        $resultado->free();
        $consultaPre->close();

        $totalSegundosEquipo = [];
        foreach ($tiemposPorEtapaYEquipo as $equiposEnEtapa) {
            foreach ($equiposEnEtapa as $idEquipo => $tiempos) {
                sort($tiempos);
                $tresMejores = array_slice($tiempos, 0, 3);
                $totalSegundosEquipo[$idEquipo] = ($totalSegundosEquipo[$idEquipo] ?? 0) + array_sum($tresMejores);
            }
        }

        asort($totalSegundosEquipo);

        $clasificacion = [];
        $posicion = 1;

        foreach ($totalSegundosEquipo as $idEquipo => $segundosTotales) {
            $horas = intdiv($segundosTotales, 3600);
            $minutos = intdiv($segundosTotales % 3600, 60);
            $segundos = $segundosTotales % 60;

            $clasificacion[] = [
                'posicion'   => $posicion++,
                'codigo_uci' => $datosEquipos[$idEquipo]['codigo_uci'],
                'equipo'     => $datosEquipos[$idEquipo]['equipo'],
                'tiempo'     => sprintf("%02d:%02d:%02d", $horas, $minutos, $segundos)
            ];
        }

        return $clasificacion;
    }


    /* Convierte cadenas de tiempo ("04h 58' 01''", "B : 10''") a segundos enteros */
    private function tiempoEnSegundos(string $tiempo): int
    {
        $limpio = trim(str_replace(['B :', 'P :', '+', 'h', "''", "'"], ' ', $tiempo));

        if ($limpio === '' || $limpio === '-') {
            return 0;
        }

        $partes = array_map('intval', preg_split('/\s+/', $limpio));

        if (count($partes) === 3) {
            return ($partes[0] * 3600) + ($partes[1] * 60) + $partes[2];
        }
        if (count($partes) === 2) {
            return ($partes[0] * 60) + $partes[1];
        }

        return $partes[0] ?? 0;
    }

} // Fin de la clase GestorBaseDatos
