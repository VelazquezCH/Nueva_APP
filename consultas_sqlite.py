import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from report_error import escribir_error
from datetime import datetime

def obtener_conexion_db():
    with sqlite3.connect("DB.db") as conn:        
        return conn

def consulta(cod):
    conn = obtener_conexion_db()
    cursor = conn.cursor()
    # conn = sqlite3.connect("D:\\proyecto\\Nueva_APP\\DB.db")
    # cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos WHERE codigo = ?", (cod,))
    resultado = cursor.fetchone()
    # conn.close()
    return resultado

def insertar(datos):
    with sqlite3.connect("DB.db") as conn:
        cursor = conn.cursor()
    resultado = consulta(datos[0])
    if resultado is None:
        # 2. Si no existe (es None), insertamos
        cursor.execute("INSERT INTO productos (codigo, marca, nombre, precio, categoria, activo) VALUES (?,?,?,?,?,1)", datos)
        conn.commit()
    else:
        print("El producto ya se encuentra registrado.")

def insertar_stock(cod, cantidad, precio):
    fecha_hora = datetime.now()
    # Todo lo que use la base de datos DEBE estar dentro del 'with'
    with sqlite3.connect("DB.db") as conn:
        cursor = conn.cursor()
        
        # 1. Obtenemos el ID del último producto insertado en esta sesión
        # Nota: Esto solo funciona si el INSERT del producto ocurrió justo antes
        cursor.execute("SELECT ID_producto FROM productos WHERE codigo = ?", (cod,))
        id_generado = cursor.fetchone()[0]
        
        # 2. Realizamos los inserts usando ese ID
        # Es mejor especificar las columnas para evitar errores futuros
        cursor.execute("INSERT INTO stock (ID_producto, cantidad) VALUES (?, ?);", 
                       (id_generado, cantidad))
        
        cursor.execute("INSERT INTO movimiento_stock (ID_producto, fecha, cantidad) VALUES (?, ?, ?);", 
                       (id_generado, fecha_hora, cantidad))
        
        cursor.execute("INSERT INTO movimiento_precio (ID_producto, fecha, precio) VALUES (?, ?, ?);", 
                       (id_generado, fecha_hora, precio))
        
        # Al salir del bloque 'with', se hace el COMMIT automáticamente

def modificar_stock(cod, cantidad):
     with sqlite3.connect("DB.db") as conn:
        fecha_hora = datetime.now()
        cursor = conn.cursor()
        cursor.execute("SELECT ID_producto FROM productos WHERE codigo = ?", (cod,))
        id_generado = cursor.fetchone()[0]
        cursor.execute("UPDATE stock SET cantidad = ? WHERE ID_producto = (SELECT ID_producto FROM productos WHERE codigo = ?);",(cantidad,cod))
        cursor.execute("INSERT INTO movimiento_stock (ID_producto, fecha, cantidad) VALUES (?, ?, ?);", 
                       (id_generado, fecha_hora, cantidad))


def consultar_inventario():
    try:
        with sqlite3.connect("DB.db") as conn:
            cursor = conn.cursor()
    except Exception as e:
        messagebox.showerror("Error", "No se pudo establecer conexion a la base de datos")
        escribir_error(e)
        return
    cursor.execute("SELECT p.ID_producto, p.codigo, p.marca, p.nombre, s.cantidad, p.precio \
                    FROM productos AS p \
                    LEFT JOIN stock s ON p.ID_producto = s.ID_producto\
                    ORDER BY p.nombre;")
    resultado = cursor.fetchall()
    if resultado:
        return resultado# devuelve una lista con tuplas
    else:
        messagebox.showerror("Error", "Base de datos VACIO.")

def insertar_modificacion(datos):
    """UPDATE productos 
SET marca = ?, nombre = ?, precio = ?, categoria = ? 
WHERE codigo = ?;
""" 
    try:
        with sqlite3.connect("DB.db") as conn:
            cursor = conn.cursor()
    except Exception as e:
        messagebox.showerror("Error", "No se pudo establecer conexion a la base de datos")
        escribir_error(e)
        return
    #datos = (datos[1], entry_marca.get(), entry_nombre.get(), precio, combobox.get())
    dato = (datos[1],datos[2],datos[3],datos[4], datos[0])
    fecha_hora = datetime.now()
    cursor.execute("SELECT ID_producto FROM productos WHERE codigo = ?", (datos[0],))
    id_generado = cursor.fetchone()
    cursor.execute("UPDATE productos SET marca = ?, nombre = ?, precio = ?, categoria = ? WHERE codigo = ?", dato)
    cursor.execute("INSERT INTO movimiento_precio (ID_producto, fecha, precio) VALUES (?, ?, ?);", (id_generado[0], fecha_hora, dato[3]))
    conn.commit()

def agregar_stock(cod, cant):
    """UPDATE stock 
SET cantidad = ? 
WHERE ID_producto = (SELECT ID_producto FROM productos WHERE codigo = ?);"""
    try:
        with sqlite3.connect("DB.db") as conn:
            cursor = conn.cursor()
    except Exception as e:
        messagebox.showerror("Error", "No se pudo establecer conexion a la base de datos")
        escribir_error(e)
        return
    cursor.execute("UPDATE stock SET cantidad = ? WHERE ID_producto = (SELECT ID_producto FROM productos WHERE codigo = ?);", (cod,cant))
    conn.commit()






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






# dato = consulta(1)

# print(dato)
# for n in dato:
#     print(n)
# # print(datetime.now())

# with sqlite3.connect("DB.db") as conn:
#     cursor = conn.cursor()
#     cursor.execute("SELECT ID_movimiento from movimiento_stock where fecha = ?;", ('2026-03-08 22:09:18.833472',))
#     dato = cursor.fetchall()
#     print("El ID de la consulta es: ", dato[0][0])







# with sqlite3.connect("DB.db") as conn:
#     cursor = conn.cursor()
#     cursor.execute("SELECT * FROM productos WHERE codigo = ?", ("1",))
#     print(cursor.fetchone())
# Aquí la conexión se cierra sola automáticamente



# # Los datos que quieres guardar
# nuevo_producto = ('2', 'Manaos', 'Lina 2.5Lts', 1500.50, 1, 1)

# # La consulta con ? como marcadores de posición
# sql = '''INSERT INTO productos (codigo, marca, nombre, precio, categoria, activo)
#          VALUES (?, ?, ?, ?, ?, ?)'''

# cursor.execute(sql, nuevo_producto)
# conn.commit() # ¡No olvides el commit para guardar los cambios!


# # 1. Buscamos si existe
# cursor.execute("SELECT 1 FROM productos WHERE codigo = ?", (nuevo_codigo,))

# if cursor.fetchone() is None:
#     # 2. Si no existe (es None), insertamos
#     cursor.execute("INSERT INTO productos (...) VALUES (...)", datos)
#     conexion.commit()
# else:
#     print("El producto ya existe en la base de datos")

