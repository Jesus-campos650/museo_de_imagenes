import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'museo.db')

def iniciarlizar_base_de_datos():
    """Inicializa la base de datos si es que no existe."""
    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()

    # Tabla principal blindada con IF NOT EXISTS
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS imagenes (
            id_imagen INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descripcion TEXT,
            ruta_archivo TEXT NOT NULL,
            tipo_filtro TEXT NOT NULL, -- 'HILOGRAMA', 'PIXELART', 'PUNTOS', 'ANIME'
            fecha_subida DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    
    conexion.commit()
    conexion.close()

def insertar_obra(titulo: str, descripcion: str, ruta_archivo: str, tipo_filtro: str):
    """Guarda una nueva imagen en la base de datos."""
    conexion = sqlite3.connect(DB_PATH)
    cursor = conexion.cursor()

    # Comando sql para insertar una nueva imagen en la tabla
    cursor.execute('''
        INSERT INTO imagenes (titulo, descripcion, ruta_archivo, tipo_filtro)
        VALUES (?, ?, ?, ?);
    ''', (titulo, descripcion, ruta_archivo, tipo_filtro))
    
    # ¡Aquí aplicamos y cerramos de forma segura!
    conexion.commit()
    conexion.close()

# Inicializa automáticamente al importar el archivo
iniciarlizar_base_de_datos()

# ------------------------------------------------------------------------------------------------------------
# Explicación de la tabla y datos adicionales (Sin sangrías para evitar errores de Python)
# ------------------------------------------------------------------------------------------------------------
# Explicación de la tabla:
# - id_imagen: Identificador único de la imagen.
# - titulo: Título de la imagen.
# - descripcion: Descripción de la imagen.
# - ruta_archivo: Ruta del archivo de la imagen en el sistema de archivos.
# - tipo_filtro: Tipo de filtro aplicado (HILOGRAMA, PIXELART, PUNTOS, ANIME).
# - fecha_subida: Fecha y hora en que la imagen fue subida de forma automática.
# 
# Datos adicionales:
# - TEXT NOT NULL: Indica que el campo no puede estar vacío.
# - AUTOINCREMENT: Hace que el ID aumente solo (+1) con cada fila nueva.
# - DATETIME DEFAULT CURRENT_TIMESTAMP: Agrega la zona horaria y fecha del sistema por defecto.