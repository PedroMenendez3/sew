class Buscador{
    constructor(){
        const lupa = document.querySelector("search label img");
        const input = document.querySelector("search input");

        this.mensaje = document.createElement("p");
        document.querySelector("search").appendChild(this.mensaje);

        lupa.addEventListener("click", this.buscar.bind(this));
        input.addEventListener("keypress", (event) => {
            if(event.key == "Enter"){
                this.buscar();
            }
        });
    }

    buscar(){
        this.limpiarBusqueda();

        const resultados = [];
        const texto = document.querySelector("search input").value.trim();
        if(texto === ""){
            return;
        }

        // Creacion del objeto RegExp con el texto a buscar
        const regexp = new RegExp(texto, "gi");

        // Obtencion de los nodos de texto del body
        const treeWalker = document.createTreeWalker(document.querySelector("body"), NodeFilter.SHOW_TEXT);

        // Primer nodo
        let node = treeWalker.nextNode();

        // Iterar sobre los resultados
        while(node){
            if(regexp.test(node.textContent)){
                resultados.push(node);
            }
            node = treeWalker.nextNode();
        }

        // Se resalta cada aparicion
        resultados.forEach((node) => {
            const partes = node.textContent.split(new RegExp(`(${texto})`, 'gi'));
            node.replaceWith(...partes.map((parte, indice) => {
                if (indice % 2 === 0) return document.createTextNode(parte);
                const marca = document.createElement('mark');
                marca.textContent = parte;
                return marca;
            }));
        })

        const marcados = document.querySelectorAll("mark");
        this.mensaje.textContent = "Resultados encontrados: " + marcados.length;

        if(marcados.length > 0){
            marcados[0].scrollIntoView({behavior: "smooth", block: "center"});
        }
    }

    limpiarBusqueda(){
        const marcados = document.querySelectorAll("mark");

        marcados.forEach((mark) => {
            const nodoTexto = document.createTextNode(mark.textContent);
            mark.replaceWith(nodoTexto);
        })

        document.body.normalize();
        this.mensaje.textContent = "";
    }
}

const buscador = new Buscador();