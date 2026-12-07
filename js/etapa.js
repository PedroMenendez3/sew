class Etapa{

    xml;
    xmlDoc;

    constructor(){
        const inputArchivo = document.querySelector('input[type="file"]');
        inputArchivo.addEventListener("change", this.cargarArchivo.bind(this));
    }

    cargarArchivo(){
        const archivo = document.querySelector('input[type="file"]').files[0];
        if(!archivo) return;
        var lector = new FileReader();
        lector.onload = () => {
            this.xml = lector.result;
            this.procesarXML();
        }
        lector.readAsText(archivo);
    }

    async procesarXML(){
        this.xmlDoc = $($.parseXML(this.xml));
        this.actualizarTitulo();
        this.generarInformacionGeneral();
        this.generarClasificaciones();
        this.generarMultimedia();
        this.generarAltimetria();

        const cargadorKML = new CargadorKML("xml/etapa.kml");
        await cargadorKML.leerArchivoKML();

        this.limpiarSelector();
    }

    actualizarTitulo(){
        const numEtapa = this.xmlDoc.find("etapa").attr("numero");
        const salidaEtapa = this.xmlDoc.find("etapa").attr("ciudad-inicial");
        const llegadaEtapa = this.xmlDoc.find("etapa").attr("ciudad-final");
        const fecha = this.xmlDoc.find("etapa").attr("fecha");

        $("main > h2").text("Etapa " + numEtapa + ": " + salidaEtapa + " a " + llegadaEtapa + " (" + fecha + ")");
    }

    generarInformacionGeneral(){
        const longitud = this.xmlDoc.find("etapa > longitud-etapa").text();
        const desnivel = this.xmlDoc.find("etapa > desnivel").text();
        const coordenadasSalida = this.xmlDoc.find("etapa > puntos > lugar-salida > longitud").text() + ", " + this.xmlDoc.find("etapa > puntos > lugar-salida > latitud").text();
        const coordenadasMeta = this.xmlDoc.find("etapa > puntos > lugar-meta > longitud").text()  + ", " + this.xmlDoc.find("etapa > puntos > lugar-meta > latitud").text();
        const tiempoGanador = this.xmlDoc.find("etapa").attr("tiempo-ganador");

        const seccion = $("<section></section>");
        const h3 = $("<h3></h3>").text("Datos");

        const listaDatos = $("<ul></ul>").append(
            $("<li></li>").text("Longitud: " + longitud + "km"),
            $("<li></li>").text("Desnivel: " + desnivel + "m"),
            $("<li></li>").text("Coordenadas de la salida: " + coordenadasSalida),
            $("<li></li>").text("Coordenadas de la meta: " + coordenadasMeta),
            $("<li></li>").text("Tiempo del ganador: " + tiempoGanador),
        );

        seccion.append(h3,listaDatos);

        const h4 = $("<h4></h4>").text("Referencias");
        const listaEnlaces = $("<ul></ul>");

        this.xmlDoc.find("etapa > referencia").toArray().forEach(element =>{
            const url = $(element).text();
            const ref = $("<a></a>").attr("href", url).attr("target", "_blank").text(url);
            listaEnlaces.append($("<li></li>").append(ref));
        });

        seccion.append(h4, listaEnlaces);

        $("main > h2").after(seccion);
    }

    generarClasificaciones(){
        const primeroEtapa = this.xmlDoc.find("etapa > primeros > clasificados-etapa[posicion = 1]").attr("nombre");
        const segundoEtapa = this.xmlDoc.find("etapa > primeros > clasificados-etapa[posicion = 2]").attr("nombre");
        const terceroEtapa = this.xmlDoc.find("etapa > primeros > clasificados-etapa[posicion = 3]").attr("nombre");

        const primeroGeneral = this.xmlDoc.find("etapa > primeros > general[posicion = 1]").attr("nombre");
        const segundoGeneral = this.xmlDoc.find("etapa > primeros > general[posicion = 2]").attr("nombre");
        const terceroGeneral = this.xmlDoc.find("etapa > primeros > general[posicion = 3]").attr("nombre");

        const primeroEquipos = this.xmlDoc.find("etapa > primeros > equipos[posicion = 1]").attr("nombre");
        const segundoEquipos = this.xmlDoc.find("etapa > primeros > equipos[posicion = 2]").attr("nombre");
        const terceroEquipos = this.xmlDoc.find("etapa > primeros > equipos[posicion = 3]").attr("nombre");

        const seccion = $("<section></section>");
        const h3 = $("<h3></h3>").text("Clasificaciones");
        
        const h4Etapa = $("<h4></h4>").text("Etapa");
        const listaEtapa = $("<ol></ol>").append(
            $("<li></li>").text(primeroEtapa),
            $("<li></li>").text(segundoEtapa),
            $("<li></li>").text(terceroEtapa),
        );

        const h4General = $("<h4></h4>").text("General");
        const listaGeneral = $("<ol></ol>").append(
            $("<li></li>").text(primeroGeneral),
            $("<li></li>").text(segundoGeneral),
            $("<li></li>").text(terceroGeneral),
        );

        const h4Equipos = $("<h4></h4>").text("Equipos");
        const listaEquipos = $("<ol></ol>").append(
            $("<li></li>").text(primeroEquipos),
            $("<li></li>").text(segundoEquipos),
            $("<li></li>").text(terceroEquipos),
        );

        seccion.append(h3, h4Etapa, listaEtapa, h4General, listaGeneral, h4Equipos, listaEquipos);
        $("main > section").last().after(seccion);
    }

    generarMultimedia(){
        const seccion = $("<section></section>");
        const h3 = $("<h3></h3>").text("Multimedia");
        seccion.append(h3);

        this.xmlDoc.find("etapa > fotografia").toArray().forEach((element,index) => {
            const ruta = $(element).text().trim();
            const alt = "Fotografia " + index + " de la etapa";
            const img = $("<img>").attr("src",ruta).attr("alt", alt);
            seccion.append(img);
        });

        this.xmlDoc.find("etapa > sonido").toArray().forEach(element => {
            const ruta = $(element).text().trim();
            const audio = $("<audio></audio>").attr("src",ruta).attr("controls", "");
            seccion.append(audio);
        });

        this.xmlDoc.find("etapa > video").toArray().forEach(element => {
            const ruta = $(element).text().trim();
            const video = $("<video></video>").attr("src",ruta).attr("controls", "");
            seccion.append(video);
        });

        $("main > section").last().after(seccion);
    }

    generarAltimetria(){
        const seccion = $("<section></section>");
        const h3 = $("<h3></h3>").text("Altimetría");

        const img = $("<img>").attr("src", "xml/altimetria.svg").attr("alt", "Altimetría de la etapa")

        seccion.append(h3, img);

        $("main > section").last().after(seccion);
       
    }

    limpiarSelector(){
        $("main > label").remove();
        $('main > input[type="file"]').remove();
    }
}

class CargadorKML{
    ruta_kml;
    xml;
    puntos_kml;
    salida;

    constructor(ruta_kml){
        this.ruta_kml = ruta_kml;
        this.xml = null;
        this.puntos_kml = [];
        this.salida = null;
    }

    async leerArchivoKML(){
        try{
            const respuesta = await fetch(this.ruta_kml);
            if (!respuesta.ok) throw new Error("No se pudo cargar el archivo");
            this.xml = await respuesta.text();
            this.procesarArchivoKML();
            this.insertarCapaKML();
        } catch (error) {
            console.error("Error al leer el archivo KML: ", error);
        }
    }

    procesarArchivoKML(){
        const kmlDoc = $($.parseXML(this.xml));
        this.puntos_kml = [];

        const coordSalida = kmlDoc.find("Point > coordinates").first().text().trim();
        const [lonSalida, latSalida] = coordSalida.split(",").map(Number); //.map(Number) convierte el texto a numero, ya que Leaflet necesita coordenadas numericas
        this.salida =  [latSalida, lonSalida];

        const textoRuta = kmlDoc.find("LineString > coordinates").text().trim();
        textoRuta.split(/\s+/).forEach(linea => { // /\s+/ expresion regular que coincide con cualquier caracter de espacio en blanco (espacio, tab y salto de linea) 
            const [lon,lat] = linea.split(",").map(Number);
            if(!isNaN(lat) && !isNaN(lon)){
                this.puntos_kml.push([lat, lon]);
            }
        });
    }

    insertarCapaKML(){
        const seccion = $("<section></section>");
        const h3 = $("<h3></h3>").text("Mapa dinámico");
        const contenedorMapa = document.createElement("div");
        
        seccion.append(h3, contenedorMapa);
        $("main > section").last().after(seccion);

        const mapa = L.map(contenedorMapa).setView(this.salida, 9);

        L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 19,
            attribution: '&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        }).addTo(mapa);

        L.marker(this.salida).addTo(mapa).bindPopup("Salida: Alcossebre");

        L.polyline(this.puntos_kml, {color: "red", weight: 4}).addTo(mapa);
    }
}

const etapa = new Etapa();