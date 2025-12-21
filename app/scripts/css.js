const compPath = "'/static/components/'"
const mainPath = "'/static/'"

let path =   mainPath 
let cPath =  compPath

//Main CSS files
let global = `${path}'globals.css'`
let gantProj = `${path}'gantproject.css'`
let overView = `${path}'projectoverview.css'`

//Compomemts CSS files
let calendar =`${cPath}'calendar.css'`
let dash = `${cPath}'dash.css'`
let modal = `${cPath}'modal.css'`
let responsive = `${cPath}'responsive.css'`
let slider = `${cPath}'slider.css'`
let topbar = `${cPath}'topbar.css'`


let arr = [global, gantProj, overView, calendar, dash, modal, responsive, slider, topbar]

function fetchOnAndOneStyles(){
let newArr = []
    arr.forEach((css) => {
        if (css) newArr.push(css)
    })
    return newArr
}


        class StyleLoader {
            constructor(styles) {
                this.styles = styles;
            }
               
            loadStyles() {
                const linkDoc = new Document();
                this.styles.forEach(style => {
                    const link = linkDoc.createElement('link');
                    link.rel = 'stylesheet';
                    link.href = style;
                    linkDoc.head.appendChild(link);
                    return linkDoc
                });
            }
        }
       
        
        const styleLoader = new StyleLoader(fetchOnAndOneStyles());
        styleLoader.loadStyles();

export { StyleLoader, fetchOnAndOneStyles };
