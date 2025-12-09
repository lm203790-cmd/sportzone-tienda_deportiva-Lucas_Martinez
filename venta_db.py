import sqlite3

DB_NAME = "sport.db"

def crear_base_ventas():
    """
    Crea la base de datos 'sport.db' con las tablas necesarias para registrar ventas y sus detalles.

    Tablas:
    1. ventas: tabla principal con id, fecha, hora y total de la venta.
    2. detalle_ventas: tabla con productos vendidos en cada venta, cantidad, precio unitario y subtotal.
    
    Características:
    - Activación de claves foráneas para mantener la integridad.
    - ON DELETE CASCADE para que al borrar una venta, se borren automáticamente sus detalles.
    """
    # Conectar a la base de datos
    conn = sqlite3.connect(DB_NAME)
    
    # Activar soporte de claves foráneas en SQLite
    conn.execute("PRAGMA foreign_keys = ON")
    
    cursor = conn.cursor()

    # Crear tabla principal de ventas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id_venta INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL
        )
    """)

    # Crear tabla de detalles de ventas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detalle_ventas (
            id_detalle INTEGER PRIMARY KEY AUTOINCREMENT,
            id_venta INTEGER NOT NULL,
            producto TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_unitario REAL NOT NULL,
            FOREIGN KEY (id_venta) REFERENCES ventas(id_venta) ON DELETE CASCADE
        )
    """)
    # Guardar cambios y cerrar conexión
    conn.commit()
    conn.close()
    
    print("Base de datos 'sport.db' creada correctamente con tablas de ventas y detalle_ventas.")


# Para ejecutar la función directamente
if __name__ == "__main__":
    crear_base_ventas()
