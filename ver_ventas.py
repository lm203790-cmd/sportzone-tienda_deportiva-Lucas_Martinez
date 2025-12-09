import sqlite3

DB_NAME = "sport.db"

def mostrar_ventas_con_detalles():
    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cursor = conn.cursor()

            # Obtener todas las ventas
            cursor.execute("SELECT id_venta, fecha, hora FROM ventas")
            ventas = cursor.fetchall()

            if not ventas:
                print("No hay ventas registradas.")
                return

            for venta in ventas:
                id_venta, fecha, hora = venta
                print(f"\nVenta ID: {id_venta} | Fecha: {fecha} | Hora: {hora}")

                # Obtener los detalles de cada venta
                cursor.execute("""
                    SELECT producto, cantidad, precio_unitario
                    FROM detalle_ventas
                    WHERE id_venta = ?
                """, (id_venta,))
                detalles = cursor.fetchall()

                if detalles:
                    total_venta = 0
                    print("Detalles de productos:")
                    for producto, cantidad, precio_unitario in detalles:
                        subtotal = cantidad * precio_unitario
                        total_venta += subtotal
                        print(f"  - Producto: {producto} | Cantidad: {cantidad} | Precio unitario: {precio_unitario:.2f} | Subtotal: {subtotal:.2f}")
                    print(f"Total de la venta: {total_venta:.2f}")
                else:
                    print("  No hay detalles para esta venta.")

    except sqlite3.Error as e:
        print("Error al acceder a la base de datos:", e)


# Ejecutar la función directamente
if __name__ == "__main__":
    mostrar_ventas_con_detalles()
