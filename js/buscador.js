class Buscador{
    constructor(){
        const lupa = document.querySelector("search label img");
        const input = document.querySelector("search input");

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
        const texto = document.querySelector("search input").value;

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
    }

    limpiarBusqueda(){
        const marcados = document.querySelectorAll("mark");

        marcados.forEach((mark) => {
            const nodoTexto = document.createTextNode(mark.textContent);
            mark.replaceWith(nodoTexto);
        })
    }
}

const buscador = new Buscador();