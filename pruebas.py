import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from report_error import escribir_error
from datetime import datetime


def obtener_conexion_db():
    with sqlite3.connect("/home/v6936c/Documentos/Trabajos/Nueva_APP/DB.db") as conn:
        cursor = conn.cursor()
    return cursor


def modificar():
    with sqlite3.connect("/home/v6936c/Documentos/Trabajos/Nueva_APP/DB.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE stock SET cantidad = cantidad-1 WHERE ID_producto = 3")
        conn.commit()
        print("dentro de def modficar()")

def nombre_tabla():
    cursor = obtener_conexion_db()
    cursor.execute("PRAGMA table_info(stock)")
    columnas = [col[1] for col in cursor.fetchall()]
    print(columnas)

def consulta(cod):
    cursor = obtener_conexion_db()
    # conn = sqlite3.connect("D:\\proyecto\\Nueva_APP\\DB.db")
    # cursor = conn.cursor()
    cursor.execute("SELECT * FROM stock WHERE ID_stock = ?", (cod,))
    resultado = cursor.fetchone()
    # conn.close()
    return resultado

def nombre_de_tablas():
    cursor = obtener_conexion_db()
    #cursor.execute("INSERT INTO ventas ")
    cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%';")
    resultado = cursor.fetchall()
    print(resultado)

def info_tabla(tabla):
    cursor = obtener_conexion_db()
    cursor.execute(f"PRAGMA table_info( {tabla} ) ;")
    resultado = cursor.fetchall()
    for col in resultado:
        print(col)

#.schema nombre_de_tu_tabla, Esto imprime la sentencia CREATE TABLE original con la definicion de cada columna
def insert_venta(fecha_hora, medio_pago, total):
    """Devuelve cid:ID de la columna.
                name: Nombre de la columna.
                type: Tipo de dato.
                notnull: 1 si no permite valores nulos, 0 si lo permite
                dflt_values: valor por defecto.
                pk: 1 si forma parte de la clave primaria 0 si no."""
    conn = sqlite3.connect("/home/v6936c/Documentos/Trabajos/Nueva_APP/DB.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO venta('fecha', 'medio_pago', 'total') values(?, ?, ?)", (fecha_hora, medio_pago, total))
    ultimo_id = cursor.lastrowid
    conn.commit()
    cursor.close()
    conn.close()
    print(f"El ID de la venta creada es: {ultimo_id}")
#print(consulta(3))
nombre_de_tablas()
info_tabla("venta")
fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
insert_venta(fecha_hora,1,1234.34)
# conn = sqlite3.connect("/home/v6936c/Documentos/Trabajos/Nueva_APP/DB.db")
# cursor = conn.cursor()
# cursor.execute("UPDATE stock SET cantidad = cantidad - 1 WHERE ID_stock = ?", (3,))
# conn.commit()
# cursor.close()
# conn.close()

