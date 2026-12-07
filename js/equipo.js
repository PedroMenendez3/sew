class Ciclista{
    dorsal;
    nacionalidad;
    nacionalidad_codigo;
    nombre;
    apellidos;
    fecha_nacimiento;

    constructor(dorsal, nacionalidad, nacionalidad_codigo, nombre, apellidos, fecha_nacimiento){
        this.dorsal = dorsal;
        this.nacionalidad = nacionalidad;
        this.nacionalidad_codigo = nacionalidad_codigo;
        this.nombre = nombre;
        this.apellidos = apellidos;
        this.fecha_nacimiento = fecha_nacimiento;
    }

    getNombreCompleto(){
        return this.nombre + " - " + this.apellidos;
    }

    getDorsal(){
        return this.dorsal;
    }

    getInformacionAdicional(){
        return this.fecha_nacimiento + ", " + this.nacionalidad;
    }
}
class Equipo{
    nombre;
    uci;
    pais;
    director;
    categoria;
    web;
    alineacion;

    constructor(nombre, uci, pais){
        this.nombre = nombre;
        this.pais = pais;
        this.uci = uci;
    }

    rellenarAtributos(director, categoria, web){
        this.categoria = categoria;
        this.director = director;
        this.web = web;
    }

    datosBasicos(){
        return this.nombre + " (" + this.uci + "), ";
    }

    getPais(){
        return this.pais;
    }

    getInformacionSecundaria(){
        return "<ul><li>Directores: " + this.director + 
        "</li><li>Categoria: " + this.categoria + "</li></ul>";
    }

    getPaginaWeb(){
        var enl = document.createElement("a"); 
        enl.href = this.web;
        enl.title = "Web del equipo"
        enl.textContent = "Web del equipo"
        document.querySelector("section:first-of-type").appendChild(enl);
    }

    async leerEquipo(){
        fetch("js/lavuelta.json")
            .then(response => response.json())
            .then(data => {
                const equipoEncontrado = data.equipos.find(equipo => equipo.codigo_uci == this.uci);
                this.alinearCiclistas(equipoEncontrado);
                this.mostrarAlineacion();
            });
    }

    alinearCiclistas(equipoEncontrado){
        this.alineacion = [];
        equipoEncontrado.corredores.forEach(corredor => {
            const newCiclista = new Ciclista(
                corredor.dorsal, 
                corredor.nacionalidad, 
                corredor.nacionalidad_codigo, 
                corredor.nombre, 
                corredor.apellidos, 
                corredor.fecha_nacimiento
            );
            this.alineacion.push(newCiclista);
        });
    }

    mostrarAlineacion(){

        const seccionAlineacion = document.querySelector("main section:nth-of-type(2)");
        this.alineacion.sort((a,b) => a.getDorsal() - b.getDorsal());

        this.alineacion.forEach(corredor =>{
            var art = document.createElement("article");

            var tit = document.createElement("h4");
            tit.textContent = corredor.getNombreCompleto();
            
            var img = document.createElement("img");
            img.alt = "imagen generica";
            img.src = "multimedia/icono-ciclista.png";
            img.width = 128; img.height = 128;
            
            var pDorsal = document.createElement("p");
            pDorsal.textContent = corredor.getDorsal();
            
            var pInfo = document.createElement("p");
            pInfo.textContent = corredor.getInformacionAdicional();

            art.append(tit,img,pDorsal,pInfo);
            seccionAlineacion.append(art);
        })
    }
}

let equipo = new Equipo("NSN Cycling Team", "NSN", "Suiza");
equipo.rellenarAtributos("Jonathan Mc Carty/Oscar Guerrero Celaya", "UCI WorldTeam", "https://www.lavuelta.es/es/equipo/NSN/nsn-cycling-team");
const seccion = document.createElement("section");

const titulo = document.createElement("h3");
titulo.textContent = equipo.datosBasicos() + equipo.getPais();
seccion.appendChild(titulo);

seccion.insertAdjacentHTML("beforeend", equipo.getInformacionSecundaria());

document.querySelector("h2:first-of-type").insertAdjacentElement("afterend", seccion);

equipo.getPaginaWeb();
equipo.leerEquipo();