class Noticias {
    busqueda;
    url;
    apikey;
    noticias;

    constructor(busqueda){
        this.busqueda = busqueda;
        this.url = "https://api.thenewsapi.com/v1/news/all";
        this.apikey = "MDWbheEUpTHpXvSnmrefvNkRb09IVqKZagSI6i5Q";
        this.noticias = [];
    }

    async buscar(){
        const consulta = this.url + "?api_token=" + this.apikey + "&search=" + encodeURIComponent(this.busqueda) + "&language=es";

        try{
            const respuesta = await fetch(consulta);
            if(!respuesta.ok) throw new Error("No se pudieron obtener las noticias");
            const datos = await respuesta.json();
            this.procesarInformacion(datos);
        } catch (error) {
            console.error("Error al obtener las noticias: " + error.message);
        }
    }

    procesarInformacion(datos){
        this.noticias = [];

        datos.data.forEach(item => {
            this.noticias.push({
                titular: item.title,
                entradilla: item.description,
                enlace: item.url,
                fuente: item.source
            })
        });

        this.mostrarNoticias();
    }

    mostrarNoticias(){
        const seccionNoticias = $("<section></section>");
        const encabezado = $("<h2></h2>").text("Noticias");
        seccionNoticias.append(encabezado);

        this.noticias.forEach(noticia => {
            const titular = $("<h3></h3>").text(noticia.titular);
            const entradilla = $("<p></p>").text(noticia.entradilla);

            const parrafoEnlace = $("<p></p>");
            const enlace = $("<a></a>").attr("href", noticia.enlace).text("Fuente: " + noticia.fuente);

            parrafoEnlace.append(enlace);
            seccionNoticias.append(titular, entradilla, parrafoEnlace);
        });

        const carrusel = $("main > article");
        if(carrusel.length > 0){
            carrusel.after(seccionNoticias);
        } else {
            $("main").append(seccionNoticias);
        }
        
    }
}

const noticias = new Noticias("Vuelta a España | NSN Cycling Team");
noticias.buscar();