document.addEventListener('DOMContentLoaded', () => {
    console.log("Programa Inicializado Correctamente")
})

window.addEventListener('mousemove', (e) => {
    document.documentElement.style.setProperty('--mouse-x', `${e.clientX}px`);
    document.documentElement.style.setProperty('--mouse-y', `${e.clientY}px`);
});

// sincronizar el texto del slider
const slider = document.getElementById('tamaño_cuadrícula');
const valorGrid = document.getElementById('valor-grid');

if (slider && valorGrid) {
    slider.addEventListener('input', () => {
        valorGrid.textContent = `${slider.value}x${slider.value}`;
    });
}

// sincronizar el color picker con el input hidden
const picker = document.getElementById('color-picker');
const colorHidden = document.getElementById('color-rgb');

if (picker && colorHidden) {
    picker.addEventListener('input', (e) => {
        colorHidden.value = e.target.value;
    });
}


document.getElementById('form-procesar').addEventListener('submit', async (e) => {
    e.preventDefault();

    const btn = document.getElementById('btn-procesar');
    btn.textContent = 'Procesando...';
    btn.disabled = true;

    const formData = new FormData(e.target);
    formData.append('titulo', 'obra temporal');
    formData.append('descripcion', 'procesada a tiempo real');

    try {
        const response = await fetch('http://127.0.0.1:8000/procesar', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            console.error(await response.text());
            throw new Error("Respuesta inválida del servidor");
        }

        const data = await response.json();

        renderizarMatriz(data.resultado)

        btn.textContent = 'Procesar Imagen';
        btn.disabled = false;

        if (data.error) {
            alert("Error del backend: " + data.error);
            return;
        }

        const filtroActual = document.querySelector(
            'input[name="tipo_filtro"]:checked'
        ).value;

    } catch (error) {
        console.error('Error al procesar la imagen:', error);
        alert("Error al procesar la imagen. Ver consola para más detalles.");
        btn.textContent = 'Procesar Imagen';
        btn.disabled = false;
    }
});


function renderizarMatriz(resultado) {

    const contenedor = document.getElementById('resultado-matriz');
    contenedor.innerHTML = '';

    const dim = resultado.dimensiones;

    contenedor.style.display = 'grid';
    contenedor.style.gridTemplateColumns = `repeat(${dim}, 1fr)`;
    contenedor.style.gridTemplateRows = `repeat(${dim}, 1fr)`;
    contenedor.style.width = '500px';
    contenedor.style.height = '500px';
    contenedor.style.backgroundColor = '#000';

    const mapa = Array.from({ length: dim }, () =>
        Array(dim).fill('#000000')
    );

    const pixeles = resultado.pixeles || resultado.matriz_pixeles || [];

    pixeles.forEach(p => {
        if (p.x >= 0 && p.x < dim && p.y >= 0 && p.y < dim) {
            mapa[p.y][p.x] = p.color;
        }
    });

    const filtroActual = document.querySelector(
        'input[name="tipo_filtro"]:checked'
    ).value;

    for (let y = 0; y < dim; y++) {
        for (let x = 0; x < dim; x++) {

            const celda = document.createElement('div');

            celda.style.backgroundColor = mapa[y][x];
            celda.style.width = '100%';
            celda.style.height = '100%';

            switch (filtroActual) {
                case 'PUNTOS':
                    if (mapa[y][x] !== '#000000') {
                        celda.style.borderRadius = '50%';
                    }
                    break;

                case 'PIXEL_ART':
                    break;

                case 'CEL_SHADING_ANIME':
                    celda.style.filter = 'brightness(1.15) saturate(1.35)';
                    break;
            }

            contenedor.appendChild(celda);
        }
    }
}

const archivo = document.getElementById("archivo");
const nombreArchivo = document.getElementById("file-name-text");

if (archivo && nombreArchivo) {

    archivo.addEventListener("change", () => {

        if (archivo.files.length > 0) {

            nombreArchivo.textContent = archivo.files[0].name;

        }

    });

}