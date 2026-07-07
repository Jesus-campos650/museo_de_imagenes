from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
from backend.models import insertar_obra
# Importamos las dos lógicas que construimos
from backend.algoritmos.hilograma import procesar_cel_shading_premiun, procesar_imagen_hibrida, procesar_anime_hibrido

app = FastAPI(title="Museo de Imágenes API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CARPETA_SUBIDAS = "salidas"
os.makedirs(CARPETA_SUBIDAS, exist_ok=True)

@app.post("/procesar")
async def procesar_imagen(
    titulo: str = Form(...),
    descripcion: str = Form(""),
    tamaño_cuadrícula: int = Form(32),
    color_rgb: str = Form("#000000"),
    tipo_filtro: str = Form(...), 
    archivo: UploadFile = File(...)
):
    """
    Endpoint único y centralizado. Recibe la orden del usuario,
    ejecuta el algoritmo correspondiente y guarda el resultado.
    """
    ruta_final = os.path.join(CARPETA_SUBIDAS, archivo.filename)
    with open(ruta_final, "wb") as buffer:
        shutil.copyfileobj(archivo.file, buffer)
        
    # Enrutador lógico basado en la decisión del usuario
    if tipo_filtro == "CARTOON_LINES":
        resultado_proceso = procesar_anime_hibrido(ruta_final, tamaño_cuadrícula, color_rgb)
    elif tipo_filtro in ["PIXEL_ART", "PUNTOS"]:
        # El motor híbrido matricial que junta coordenadas (X, Y) y líneas base
        resultado_proceso = procesar_imagen_hibrida(ruta_final, tamaño_cuadrícula)
    elif tipo_filtro == "CEL_SHADING_ANIME":
        resultado_proceso = procesar_cel_shading_premiun(ruta_final, tamaño_cuadrícula, k_colores=8)
    else:
        return {"error": "Tipo de filtro no soportado"}
        
    # Guardamos en la base de datos con el tipo exacto seleccionado
    insertar_obra(
        titulo=titulo,
        descripcion=f"{descripcion} | Grid: {tamaño_cuadrícula}",
        ruta_archivo=ruta_final,
        tipo_filtro=tipo_filtro
    )
    
    return {
        "mensaje": f"Filtro {tipo_filtro} aplicado con éxito",
        "resultado": resultado_proceso
    }