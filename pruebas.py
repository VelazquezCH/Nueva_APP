import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from report_error import escribir_error
from datetime import datetime


def obtener_conexion_db():
    with sqlite3.connect("DB.db") as conn:
        cursor = conn.cursor()
    return conn


def modificar():
    with sqlite3.connect("DB.db") as conn:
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
    """devuelve ID_stock, ID_producto, cantidad"""
    conn = obtener_conexion_db()
    cursor = conn.cursor()
    # conn = sqlite3.connect("D:\\proyecto\\Nueva_APP\\DB.db")
    # cursor = conn.cursor()
    cursor.execute("SELECT * FROM stock WHERE ID_stock = ?", (cod,))
    resultado = cursor.fetchone()
    # conn.close()
    return resultado

def nombre_de_tablas():
    conn = obtener_conexion_db()
    cursor = conn.cursor()
    #cursor.execute("INSERT INTO ventas ")
    cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%';")
    resultado = cursor.fetchall()
    print(resultado)

def info_tabla(tabla):
    """Devuelve cid:ID de la columna.
                    name: Nombre de la columna.
                    type: Tipo de dato.
                    notnull: 1 si no permite valores nulos, 0 si lo permite
                    dflt_values: valor por defecto.
                    pk: 1 si forma parte de la clave primaria 0 si no."""
    conn = obtener_conexion_db()
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info( {tabla} ) ;")
    resultado = cursor.fetchall()
    for col in resultado:
        print(col)

#.schema nombre_de_tu_tabla, Esto imprime la sentencia CREATE TABLE original con la definicion de cada columna


def insert_venta(fecha_hora, medio_pago, total, efectivo, transferencia ):    
    conn = sqlite3.connect("DB.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO venta('fecha', 'medio_pago', 'total', 'efectivo', 'transferencia') values(?, ?, ?, ?, ?)", (fecha_hora, medio_pago, total, efectivo, transferencia))
    ultimo_id = cursor.lastrowid #En este caso devuelve el id de la ultima ejecucion.
    conn.commit()
    conn.close()
    print(f"El ID de la venta creada es: {ultimo_id}")
    return ultimo_id

def venta_producto(ID_venta, ID_producto, cantidad, precio):
    conn = obtener_conexion_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO venta_producto ('ID_venta', 'ID_producto', 'cantidad', 'precio') VALUES (?,?,?,?);",(ID_venta,ID_producto, cantidad, precio))
    conn.commit()
    conn.close()

def reduccion_stock(ID_producto, cantidad):#ID_stock ID_producto, cantidad
    conn = obtener_conexion_db()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE stock SET cantidad = cantidad - {cantidad} WHERE ID_producto = {ID_producto}")
    conn.commit()
    conn.close()


def modificar_stock(cod, cantidad):
     with sqlite3.connect("DB.db") as conn:
        fecha_hora = datetime.now()
        cursor = conn.cursor()
        cursor.execute("SELECT ID_producto FROM productos WHERE ID_stock = ?", (cod,))
        id_generado = cursor.fetchone()
        print(id_generado)
        # cursor.execute("UPDATE stock SET cantidad = ? WHERE ID_producto = (SELECT ID_producto FROM productos WHERE codigo = ?);",(cantidad,cod))
        # cursor.execute("INSERT INTO movimiento_stock (ID_producto, fecha, cantidad) VALUES (?, ?, ?);", 
        #                (id_generado, fecha_hora, cantidad))



modificar_stock(9,30)
print(consulta(9))

    # conn = obtener_conexion_db()
    # cursor = conn.cursor()

    # cursor.execute("INSERT INTO venta('fecha', 'medio_pago', 'total') values(?, ?, ?)", (ID_venta, ID_producto, cantidad))
    # cursor.execute("SELECT * FROM venta")
    # venta = cursor.fetchall()
    # print(venta)
    # conn.commit()

    






# print(consulta(3))
# nombre_de_tablas()
# info_tabla("stock")
# fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
# venta_producto(fecha_hora,1, 1234, 123)
#insert_venta(fecha_hora,1,1234.34)
# conn = sqlite3.connect("/home/v6936c/Documentos/Trabajos/Nueva_APP/DB.db")
# cursor = conn.cursor()
# cursor.execute("UPDATE stock SET cantidad = cantidad - 1 WHERE ID_stock = ?", (3,))
# conn.commit()
# cursor.close()
# conn.close()
# reduccion_stock(9,2)


