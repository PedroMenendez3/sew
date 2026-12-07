class Formulario{

    dureza;
    descripcion;
    usuario;
    puntuacion;

    constructor(){
        this.puntuacion = 0;
        document.querySelector("button[type='submit']").addEventListener("click", this.analizar.bind(this));
    }

    analizar(event){
        event.preventDefault();

        var button = event.target;
        var form = button.closest("form");

        this.dureza = form.querySelector("input[name='dureza']").value;
        this.descripcion = form.querySelector("textarea[name='descripcion']").value;
        this.usuario = form.querySelector("input[name='estudiante']").value;

        var tipo_etapa_check = form.querySelector("input[name='tipo_etapa']:checked");
        var tipo_etapa = tipo_etapa_check ? tipo_etapa_check.value : "";

        if(form.querySelector("input[name='numero']").value == 6) this.puntuacion++;
        if(form.querySelector("input[name='fecha']").value == "2026-08-22") this.puntuacion++; 
        if(form.querySelector("select[name='salida']").value == "Alcossebre") this.puntuacion++;
        if(form.querySelector("select[name='llegada']").value == "Castelló") this.puntuacion++;
        if(form.querySelector("input[name='longitud']").value == 177.5) this.puntuacion++;
        if(form.querySelector("input[name='desnivel']").value == 3080) this.puntuacion++;
        if(tipo_etapa == "Media montaña") this.puntuacion++;

        if(form.querySelectorAll("input[name='hitos']:checked").length == 2 && 
           form.querySelector("#puerto_montana").checked && 
           form.querySelector("#sprint_intermedio").checked) this.puntuacion++;

        this.calificar();

        this.puntuacion = 0;
    }

    calificar(){
        var form = document.querySelector("form");
        var parr = document.createElement("p");

        parr.textContent = this.usuario + " has obtenido " + this.puntuacion + " puntos, la dureza que has asignado a la etapa es " 
                            + this.dureza + " y tu descripción " + this.descripcion;

        form.insertAdjacentElement("afterend", parr);
    }
}

const formulario = new Formulario();