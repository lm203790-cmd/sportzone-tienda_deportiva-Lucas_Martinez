import sqlite3
import hashlib

# Nombre de la base de datos
DB_NAME = "sport.db"

def crear_base():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Crear tabla de usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            nombre TEXT NOT NULL
        )
    """)

    # Insertar un usuario de prueba si no existe
    username = "admin"
    password = "admin123"
    hashed = hashlib.sha256(password.encode()).hexdigest()

    cursor.execute("SELECT * FROM usuarios WHERE username = ?", (username,))
    existe = cursor.fetchone()

    if not existe:
        cursor.execute(
            "INSERT INTO usuarios (username, password, nombre) VALUES (?, ?, ?)",
            (username, hashed, "Administrador del Sistema")
        )
        print("Usuario admin creado (admin / admin123).")
    else:
        print("El usuario admin ya existe.")

    conn.commit()
    conn.close()
    print("Base de datos 'sport.db' creada correctamente.")

if __name__ == "__main__":
    crear_base()
