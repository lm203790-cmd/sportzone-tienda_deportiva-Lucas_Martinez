import sqlite3
from datetime import datetime

DB_NAME = "sport.db"

def guardar_venta_desde_carrito(carrito):
    """
    Guarda una venta en 'ventas' y sus detalles en 'detalle_ventas'
    basado en el contenido del carrito.

    Parámetros:
    - carrito: Lista de diccionarios con cada producto:
        [
            {"producto": "Zapato", "cantidad": 2, "precio_unitario": 1500.0},
            {"producto": "Remera", "cantidad": 1, "precio_unitario": 800.0},
        ]
    """
    if not carrito:
        print("El carrito está vacío. No se puede guardar la venta.")
        return

    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    # Fecha y hora actual
    ahora = datetime.now()
    fecha = ahora.strftime("%Y-%m-%d")
    hora = ahora.strftime("%H:%M:%S")

    # Insertar la venta
    cursor.execute("""
        INSERT INTO ventas (fecha, hora)
        VALUES (?, ?)
    """, (fecha, hora))
    
    id_venta = cursor.lastrowid

    # Insertar los detalles de la venta
    for item in carrito:
        subtotal = item["cantidad"] * item["precio_unitario"]
        cursor.execute("""
            INSERT INTO detalle_ventas (id_venta, producto, cantidad, precio_unitario)
            VALUES (?, ?, ?, ?)
        """, (id_venta, item["producto"], item["cantidad"], item["precio_unitario"]))

    conn.commit()
    conn.close()
    print(f"Venta guardada correctamente con id {id_venta}")

