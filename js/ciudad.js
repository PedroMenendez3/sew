class Ciudad{
    nombre;
    pais;
    gentilicio;
    poblacion;
    coordenadas;
    apikey;
    datosMeteo;

    constructor(nombre, pais, gentilicio){
        this.nombre = nombre;
        this.pais = pais;
        this.gentilicio = gentilicio;
        this.apikey = "2d3c648c301b6c318ae83051532d8324";
    }

    rellenarAtributos(poblacion, coordenadas){
        this.poblacion = poblacion;
        this.coordenadas = coordenadas;
    }

    getCiudad(){
        return this.nombre;
    }

    getPais(){
        return this.pais;
    }

    getInformacionSecundaria(){
        return "<ul><li>Gentilicio: " + this.gentilicio + 
        "</li><li>Poblacion: " + this.poblacion + "</li></ul>";
    }

    escribeCoordenadas(){
        var par = document.createElement("p"); 
        par.textContent = "Coordenadas: " + this.coordenadas; 
        document.querySelector("section:first-of-type").appendChild(par);
    }

    getMeteorologia(){

        const [lat, lon] = this.coordenadas.split(",").map(coord => coord.trim());
        const url = "https://api.openweathermap.org/data/2.5/weather?lat=" + lat + "&lon=" + lon + "&mode=xml&units=metric&lang=es&appid=" + this.apikey;

        $.ajax({
            dataType: "xml",
            url: url,
            method: 'GET',
            success: (datos) => {
                this.procesarXML(datos);
            },
            error: () => {
                console.error("Error al obtener los datos de OpenWeatherMap");
            }
        });
    }

    procesarXML(datos){
        this.datosMeteo = {
            temperatura: $("temperature", datos).attr("value"),
            sensacion: $("feels_like", datos).attr("value"),
            humedad: $("humidity", datos).attr("value"),
            presion: $("pressure", datos).attr("value"),
            vientoVelocidad: $("wind speed", datos).attr("value"),
            vientoDireccion: $("wind direction", datos).attr("value"),
            salidaSol: $("sun", datos).attr("rise").split("T")[1],
            puestaSol: $("sun", datos).attr("set").split("T")[1],
            icono: $("weather", datos).attr("icon"),
            descripcion: $("weather", datos).attr("value"),
        }

        this.mostrarMeteorologia();
    }

    mostrarMeteorologia(){

        const fechaHoy = new Date().toLocaleDateString("es-ES");
        const seccionMeteo = $("<section></section>");
        const encabezado = $("<h3></h3>").text("El tiempo meteorológico hoy (" + fechaHoy + ")");

        const iconoImg = $("<img>").attr("src", "https://openweathermap.org/img/wn/" + this.datosMeteo.icono + "@2x.png")
            .attr("alt", this.datosMeteo.descripcion);

        const lista = $("<ul></ul>");
        lista.append(
            $("<li></li>").text("Temperatura actual: " + this.datosMeteo.temperatura + " ºC"),
            $("<li></li>").text("Sensación térmica: " + this.datosMeteo.sensacion + " ºC"),
            $("<li></li>").text("Humedad: " + this.datosMeteo.humedad + "%"),
            $("<li></li>").text("Presión atmosférica: " + this.datosMeteo.presion + " hPa"),
            $("<li></li>").text("Viento: " + this.datosMeteo.vientoVelocidad + " m/s (" + this.datosMeteo.vientoDireccion + ")"),
            $("<li></li>").text("Salida del sol: " + this.datosMeteo.salidaSol),
            $("<li></li>").text("Puesta del sol: " + this.datosMeteo.puestaSol)
        );

        seccionMeteo.append(encabezado, iconoImg, lista);
        $("main").append(seccionMeteo);
    }
}

let ciudad = new Ciudad("Alcossebre", "España", "Alcalaíno/a");
ciudad.rellenarAtributos("2.326","40.2511998467193, 0.28118209464613875" )
const seccion = document.createElement("section");

const titulo = document.createElement("h3");
titulo.textContent = ciudad.getCiudad() + ", " + ciudad.getPais();
seccion.appendChild(titulo);

seccion.insertAdjacentHTML("beforeend", ciudad.getInformacionSecundaria());

document.querySelector("h2:first-of-type").insertAdjacentElement("afterend", seccion);

ciudad.escribeCoordenadas();
ciudad.getMeteorologia();