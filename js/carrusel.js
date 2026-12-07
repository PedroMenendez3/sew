class Carrusel{

    busqueda;
    actual;
    maximo;
    fotografias;

    constructor(busqueda){
        this.busqueda = busqueda;
        this.actual = 0;
        this.maximo = 4;
        this.fotografias = [];
    }

    getFotografias(){
        const flickrAPI = "https://api.flickr.com/services/feeds/photos_public.gne?jsoncallback=?"
        var self = this;

        $.getJSON(flickrAPI,
            {
                tags: self.busqueda,
                tagmode: "any",
                format: "json"
            })
        .done((data) => {
            data.items.forEach(element => {
                element.media.m = element.media.m.replace("_m.", "_z.");
            });

            this.procesarJSONFotografias(data);
        });
    }

    procesarJSONFotografias(data){
        for(let i = 0; i <= this.maximo && i<data.items.length; i++){
            this.fotografias.push({
                titulo: data.items[i].title,
                url: data.items[i].media.m
            });
        }

        if(this.fotografias.length > 0){
            this.mostrarFotografias();
        }

    }

    mostrarFotografias(){
        const fotoActual = this.fotografias[this.actual];

        const articulo = $("<article></article>");
        const encabezado = $("<h2></h2>").text("Instantáneas de LaVuelta");
        const imagen = $("<img>").attr("src", fotoActual.url).attr("alt", fotoActual.titulo);

        articulo.append(encabezado, imagen);
        const seccionNoticias = $("main > section");
        if(seccionNoticias.length > 0){
            seccionNoticias.before(articulo);
        } else {
            $("main").append(articulo);
        }
       

        setInterval(this.cambiarFotografia.bind(this), 3000);
    }

    cambiarFotografia(){
        if(this.actual == this.maximo){
            this.actual = 0;
        } else {
            this.actual++;
        }

        const siguienteFoto = this.fotografias[this.actual];
        $("article h2 + img").attr("src", siguienteFoto.url).attr("alt", siguienteFoto.titulo);
    }
}

const carrusel = new Carrusel("LaVuelta 2026");
carrusel.getFotografias();