import cv2
import numpy as np

def procesar_imagen_hibrida(ruta_imagen: str, tamaño_cuadrante: int = 100):
    """
    MÓDULO TRADICIONAL: Toma una imagen, la redimensiona proporcionalmente a un contenedor cuadrado,
    extrae las coordenadas (X, Y) para el Pixel Art/Nonograma y genera
    las líneas de hilos tradicionales.
    """
    img = cv2.imread(ruta_imagen)
    if img is None:
        return {"error": "No se pudo leer la imagen"}

    alto_orig, ancho_orig, _ = img.shape
    escala = tamaño_cuadrante / max(alto_orig, ancho_orig)
    
    nuevo_ancho = int(ancho_orig * escala)
    nuevo_alto = int(alto_orig * escala)
    img_pequeña = cv2.resize(img, (nuevo_ancho, nuevo_alto), interpolation=cv2.INTER_AREA)
    
    lienzo_cuadrado = np.zeros((tamaño_cuadrante, tamaño_cuadrante, 3), dtype=np.uint8)
    offset_x = (tamaño_cuadrante - nuevo_ancho) // 2
    offset_y = (tamaño_cuadrante - nuevo_alto) // 2
    lienzo_cuadrado[offset_y:offset_y+nuevo_alto, offset_x:offset_x+nuevo_ancho] = img_pequeña

    datos_matriz = []
    lineas_hilograma = []
    
    for y in range(tamaño_cuadrante):
        for x in range(tamaño_cuadrante):
            b, g, r = lienzo_cuadrado[y, x]
            if not (b == 0 and g == 0 and r == 0):
                color_hex = f"#{r:02x}{g:02x}{b:02x}"
                datos_matriz.append({"x": x, "y": y, "color": color_hex})
                
                luminancia = 0.299 * r + 0.587 * g + 0.114 * b
                if luminancia < 128:
                    lineas_hilograma.append({
                        "desde": {"x": x, "y": y},
                        "hasta": {"x": x + 1, "y": y + 1},
                        "color": color_hex
                    })

    return {
        "dimensiones": tamaño_cuadrante,
        "total_pixeles_activos": len(datos_matriz),
        "matriz_pixeles": datos_matriz,
        "vectores_hilograma": lineas_hilograma
    }

def procesar_anime_hibrido(ruta_imagen: str, tamaño_cuadricula: int = 32, color_activo_hex: str = "#000000"):
    #1 Cargar la imagen
    imagen = cv2.imread(ruta_imagen)
    if imagen is None:
        return {"error": "No se pudo cargar la imagen. Verifica la ruta proporcionada."}
    #2 procesar escala de grises para procesar bordes
    gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
    #3 aplicar desenfoque sutil para reducir ruido
    desenfoque = cv2.GaussianBlur(gris, (5, 5), 0)
    #4 aplicar detección de bordes con Canny (caricatura de contornos)
    bordes = cv2.Canny(desenfoque, 50, 150)
    #5 redimensionar los bordes detectados al tamaño de la cuadricula
    bordes_resumidos = cv2.resize(bordes, (tamaño_cuadricula, tamaño_cuadricula), interpolation=cv2.INTER_AREA)

    #6 prepara la estructura de datos para almacenar los resultados
    matriz_pixeles_limpios = []
    lineas_anime = []

    #7 limpiar el '#' cuando sea necesario
    hex_limpio = color_activo_hex.lstrip('#')

    #8 recorrer la grilla matricial x, y buscando los bordes dibujados
    for y in range(tamaño_cuadricula):
        for x in range(tamaño_cuadricula):
            if bordes_resumidos[y, x] > 0:  
                #9 guardamos el punto exacto de la matriz de pixeles limpios
                matriz_pixeles_limpios.append({"x": x, "y": y, "color": color_activo_hex})

                #dibujamos un mini segmento que representa el punto del borde
                lineas_anime.append({
                    "desde": {"x": x, "y": y},
                    "hasta": {"x": x, "y": y},
                    "color": color_activo_hex
                    })
    
    #10 devolver la estructura de datos con los resultados
    return {
        "dimensiones": tamaño_cuadricula,
        "malla_detectada": len(matriz_pixeles_limpios) > 0,
        "total_cuadrados": len(matriz_pixeles_limpios),
        "pixeles": matriz_pixeles_limpios,
        "lineas_caricatura": lineas_anime
    }

def procesar_cel_shading_premiun(ruta_imagen: str, tamaño_cuadricula: int = 64, k_colores: int = 8):
    #1 leer la imagen original
    img = cv2.imread(ruta_imagen)
    if img is None:
        return {"error": "No SE Pudo leer la imagen"}
    
    #2 filtro bilateral: Suavizamos la piel y mantenemos bordes duros para exagerar el efecto pintura/manga
    suave = cv2.bilateralFilter(img, d=9, sigmaColor=75, sigmaSpace=75)
    for _ in range(2):
        suave = cv2.bilateralFilter(suave, d=9, sigmaColor=75, sigmaSpace=75)

    #3. K-MEANS CLUSTERING: reduce la paleta de colores a k_colores exactos (elimina degradados)
    data = suave.reshape((-1, 3))
    data = np.float32(data)

    #Criterios de parada del algoritmo matematico
    criterios = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    _, etiquetas, centros = cv2.kmeans(data, k_colores, None, criterios, 10, cv2.KMEANS_RANDOM_CENTERS)

    #Reconstruir la imagen con los colores limitados
    centros = np.uint8(centros)
    img_posteriada = centros[etiquetas.flatten()]
    img_posteriada = img_posteriada.reshape((suave.shape))

    #4 Redimenzionas: achicamos la imagen final usando vecinos cercanos para que los bloques queden limpios
    img_resumida = cv2.resize(img_posteriada, (tamaño_cuadricula, tamaño_cuadricula), interpolation = cv2.INTER_NEAREST)

    matriz_pixeles = []

    #5 mapear los pixeles para Front end
    for y in range(tamaño_cuadricula):
        for x in range(tamaño_cuadricula):
            b, g, r = img_resumida[y, x]
            color_hex = f"#{r:02x}{g:02x}{b:02x}"
            #opc(renderizamos para transparencia)
            matriz_pixeles.append({
                "x": x,
                "y": y,
                "color": color_hex
            })

    return {
        "dimensiones": tamaño_cuadricula,
        "total_cuadrados": len(matriz_pixeles),
        "pixeles": matriz_pixeles
    }