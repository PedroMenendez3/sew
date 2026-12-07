class Menu{
    button;
    menu;

    constructor(){
        this.button = document.querySelector("header > button");
        this.menu = document.querySelector("nav");

        this.button.addEventListener("click", this.desplegar.bind(this));
    }

    desplegar(){
        var abierto = this.menu.classList.toggle("abierto");

        if(abierto){
            this.button.textContent = "x";
            this.button.setAttribute("aria-expanded", "true");
        } else {
            this.button.textContent = "☰";
            this.button.setAttribute("aria-expanded", "false");
        }
    }
}

const menu = new Menu();