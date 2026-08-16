import sys
import tkinter as tk
from tkinter import messagebox, ttk
from consultas_sqlite import consulta, consultar_inventario, obtener_conexion_db, insert_venta, venta_producto, reduccion_stock
from datetime import datetime
# from verificar.al_cambiar_foco_cursor import pasar_int, pasar_float, validar_numero_float, validar_numero_int
# from utilidades.utilidades import suma_total, funcion_label_total

"""Linea 104, comenzar a realizar evento para el boton confirmar compra, guardar la venta, productos descointar del stock"""

"""linea 77 para modificar precio del producto en la tabla stock."""


def main():

    #Insertar producto del codigo leido a la tabla
    def insert_treeviews(treeviews, cod):
        datos = consulta(cod)
        if datos:
            cant = pasar_int(entry_cantidad.get())
            precio_uni = pasar_float(datos[4])
            precio = cant * precio_uni
            treeviews.insert("", "end", values = (datos[0], datos[3], cant, precio_uni, precio ))
            entry_codigo.delete(0,tk.END)   
            entry_cantidad.delete(0,tk.END)
            entry_cantidad.insert(0,1)
            funcion_label_total(treeviews, label_total_1)
        else:
            messagebox.showerror("Error", "no ingerso ningun código")

    def llenar_tabla_stock(treeviews):
        contador = 1
        datos = consultar_inventario()
        for n in datos:
            treeviews.insert("","end", values = (contador,n[0], n[1], n[2], n[3], n[4], n[5])) 
            contador += 1

    def button_actualizar(treeviews):
        limpiar_treeview(treeviews)
        llenar_tabla_stock(treeviews)

    def button_agregar_ala_lista(treeviews, treeviews_2):
        seleccion = treeviews.selection()
        if seleccion:
            item_id = seleccion[0]  # Tomamos solo el primero de las lineas seleccionadas(si es que se eligue varias lineas)
            valores = treeviews.item(item_id, "values")
            insert_treeviews(treeviews_2, valores[2])

    def button_modificar_precio(treeviews):
        seleccion = treeviews.selection()
        if seleccion:
            item_id = seleccion[0]
            valores = treeviews.item(item_id, "values")
            respuesta = messagebox.askyesno(title="Confirmación", message="¿Desea modificar?")
            if respuesta:  
                # Crear ventana secundaria
                sec = tk.Toplevel(root)
                sec.title("Modificar precio")
                sec.geometry("270x250")

                # Hacerla modal (bloquea la principal)
                sec.grab_set()

                tk.Label(sec, text="Codigo: ").grid(column=0, row=0, padx=10, pady=5)
                tk.Label(sec, text=valores[2]).grid(column=1, row=0, padx=10, pady=5)

                tk.Label(sec, text="Marca: ").grid(column=0, row=1)
                tk.Label(sec, text=valores[3]).grid(column=1, row=1, padx=10, pady=5)
                

                tk.Label(sec, text="Nombre: ").grid(column=0, row=2, padx=10, pady=5)
                tk.Label(sec, text=valores[4]).grid(column=1, row=2, padx=10, pady=5)

                tk.Label(sec, text="Precio: ").grid(column=0, row=3, padx=10, pady=5)
                entry_precio = tk.Entry(sec)
                entry_precio.grid(column=1, row=3, padx=10, pady=5)
                entry_precio.insert(0,valores[6])

                def modificar():
                    """Modificar en la base de datos, falta hacer scripts"""
                    print("Estamos en la ventana modificar precio")
                            # Capturamos los datos RECIÉN cuando se pulsa el botón
                    precio = pasar_float(entry_precio.get())                   

                tk.Button(sec, text="Guardar", command=modificar).grid(column=0, row=6, padx=10, pady=10)
                    # Botón Cancelar
                tk.Button(sec, text="Cancelar", command=sec.destroy).grid(column=1, row=6, padx=10, pady=10)
                
                sec.wait_window(sec)# Evitar que se abra otra ventana hasta cerrar esta

            else:
                return
        else:
            return messagebox.showinfo(title="Aviso", message="Debe selecionar un producto a modificar.")

    def confirmar(treeview, entry_nombre_cliente, label_total_1, 
                label_total, label_vuelto, entry_efectivo, radiobuton_var):
        """Recorre treeview para obtener los datos y guardar en la db, ventas y stock"""
        conn = obtener_conexion_db()
        cursor = conn.cursor()
        if treeview.get_children():
            fecha_hora = datetime.now()
            total = suma_total(treeview)
            nombre = entry_nombre_cliente.get()
            tipo_pago = radiobuton_var.get()
            monto = calcular_con_transferencia(radiobuton_var, 
                suma_total(treeview_tabla_principal), 
                entry_efectivo, label_total, label_vuelto)
            efectivo = monto[2]
            transferencia = monto[1]
            id_venta = insert_venta(fecha_hora, tipo_pago, total,  efectivo, transferencia)

            for row in treeview.get_children():
                values = treeview.item(row, "values")
                id_producto = values[0]
                cantidad = values[2]
                precio = values[3].replace("$","").replace(",","").strip()
                precio = float(precio)
                venta_producto(id_venta,id_producto, cantidad, precio)
                reduccion_stock(id_producto, cantidad)
            conn.commit()
            limpiar_treeview(treeview)
            label_cero(label_total_1, label_total, label_vuelto, entry_efectivo)
            conn.close()
        else:
            messagebox.showinfo("Aviso", "Tabla vacia.")
        pass


    def quitar_select(treeview, label):
        try:
            seleccionados = treeview.selection()#devuelve tupla (I001,)
            respuesta = messagebox.askyesno("Aviso", "Esta por quitar, ¿Desea continuar?")
            if respuesta:
                for item in seleccionados:
                    treeview.delete(item)
                suma_total(treeview)
                funcion_label_total(treeview, label)
        except ValueError:
            messagebox.showerror("Error", "Debe seleccionar un elemento a quitar.")

    def button_cancelar(treeview, label_1, label_2, label_3, monto_entry):
        respuesta = messagebox.askyesno("Aviso", "Esta por cancelar, ¿Desea continuar?")
        if respuesta:
            limpiar_treeview(treeview)
            label_cero(label_1, label_2, label_3, monto_entry)

    def calcular_con_transferencia(radiobutton_var, funcion, monto_entry, label_total, label_vuelto):
        porcentaje = 10
        total = funcion
        try:
            monto = float(monto_entry.get())
        except ValueError:
            monto = 0

        seleccion = radiobutton_var.get()

        if seleccion == 1:
            if not monto > total:
                messagebox.showinfo("Aviso", message="El monto debe ser mayor.")
                return
            resultado = monto - total
            label_total.config(text=f"Total: ${total:,.2f}")
            label_vuelto.config(text=f"Vuelto: ${resultado:,.2f}")
            return total, 0, monto

        elif seleccion == 3:
            if not monto > 0:
                messagebox.showinfo("Aviso", message="El monto debe ser mayor.")
                return
            resultado_efectivo = total - monto
            resultado_transferencia = resultado_efectivo + (resultado_efectivo * porcentaje / 100)
            label_total.config(text=f"Falta: ${resultado_efectivo:,.2f}")
            label_vuelto.config(text=f"Transferencia: ${resultado_transferencia:,.2f}")
            return resultado_efectivo, resultado_transferencia, monto

        elif seleccion == 2:
            resultado_transferencia = total + (total * porcentaje / 100)
            label_total.config(text=f"Total: ${total:,.2f}")
            label_vuelto.config(text=f"Transferencia: ${resultado_transferencia:,.2f}")
            monto_entry.delete(0,tk.END)
            monto_entry.insert(0,0)
            return 0, resultado_transferencia, monto
        
#---------------------------------------------------------------------------------------------------------------        


        
    def limpiar_treeview(treeview):
        for item in treeview.get_children():
                treeview.delete(item)

    def label_cero(label_1, label_2, label_3, monto_entry):
        label_1.config(text=f"Total: ${0:,.2f}")
        label_2.config(text=f"Total: ${0:,.2f}")
        label_3.config(text=f"Vuelto: ${0:,.2f}")
        monto_entry.delete(0,tk.END)
        monto_entry.insert(0,0)


    def suma_total(treeview):
        total_compra = 0
        for item in treeview.get_children():
            valores = treeview.item(item, "values")
            precio = valores[4]
            precio = float(precio.replace("$", "").replace(",", "").strip())
            total_compra += precio    
        return total_compra


    def funcion_label_total(treeview, label):
        total_compra = suma_total(treeview)
        label.config(text=f"Total: ${total_compra:,.2f}") 


#--------------------------------------------------------------------------



    ruta = "error.txt"

    def escribir_error(errores):
        with open(ruta, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now()}] {str(errores)}\n")


#-----------------------------------------------------------------------------

    def pasar_int(num):
        try:
            valor = int(num)
            if valor > 0:
                print(f"Mayor a 0 el  valor es:{valor}")
                return valor
            else:
                escribir_error(valor)
                messagebox.showinfo("Importante", message="debe ingresar un número entero mayor a cero.")
        except Exception as e :
            messagebox.showinfo("Importante", message="debe ingresar un número entero.")
            escribir_error(e)

    def pasar_float(num):
        try:
            valor = float(num)
            if valor > 0:
                # print(f"Mayor a 0 el  valor es: {valor}")
                return valor
            else:
                escribir_error(valor)
                messagebox.showinfo("Importante", message="debe ingresar un número entero mayor a cero.")
        except Exception as e :
            messagebox.showinfo("Importante", message="debe ingresar un número.")
            escribir_error(e)

    def validar_numero_float(event):
        valor = event.widget.get()
        if valor:  # Solo validar si no está vacío
            try:
                # Intenta convertir a float para aceptar ambos (int y float)
                float(valor)
                event.widget.config(bg="white") # Todo bien
            except ValueError:
                event.widget.config(bg="#ffcccc") # Fondo rojo si hay error
                messagebox.showerror("Error de entrada", f"'{valor}' no es un número válido.")
                event.widget.focus_set() # Devuelve el foco al campo erróneo

    def validar_numero_int(event):
        valor = event.widget.get()
        if valor:  # Solo validar si no está vacío
            try:
                # Intenta convertir a float para aceptar ambos (int y float)
                int(valor)
                event.widget.config(bg="white") # Todo bien
            except ValueError:
                event.widget.config(bg="#ffcccc") # Fondo rojo si hay error
                messagebox.showerror("Error de entrada", f"'{valor}' no es un número válido.")
                event.widget.focus_set() # Devuelve el foco al campo erróneo

        
    root = tk.Tk()
    root.title("Comercio Laura")
    
    #Configurar dimensiones estándar (Ancho x Alto)
    root.geometry("1400x550")
    
    #activar modo Follscreen
    root.attributes('-fullscreen', True)

    #función para alternar o salir de pantalla completa
    def toggle_fullscreen(event=None):
        estado_actual = root.attributes("-fullscreen")
        root.attributes("-fullscreen", not estado_actual)
    
    #Opcional: Para poder salir de la pantalla completa
    root.bind("<Escape>", toggle_fullscreen)

    # --------------------------Crear barra de menú--------------------------
    barra_menu = tk.Menu(root)
    root.config(menu=barra_menu)
    

    #--------------------------Menú de acciones--------------------------7797470008935
    
    menu_opciones = tk.Menu(barra_menu, tearoff=0)
    barra_menu.add_cascade(label="Opciones", menu=menu_opciones)

    # menu_opciones.add_command(label="Producto mas vendido", command=estadistica)
    # menu_opciones.add_command(label="Agregar Stock", command=ventana_agregar_stock)
    # menu_opciones.add_command(label="Agregar producto", command=agregar_producto_db)
    # menu_opciones.add_separator()
    # menu_opciones.add_command(label="Salir", command=root.quit)

    #---------------------- widgets principales--------------------

    label_nombre_cliente = tk.Label(root, text="Nombre :")
    label_nombre_cliente.grid(row=0, column=0, padx=10, pady=10)
    
    entry_nombre_cliente = ttk.Entry()
    entry_nombre_cliente.grid(row=0, column=1, padx=10, pady=10)

    label_codigo =  tk.Label(root, text="Codigo :")
    label_codigo.grid(row=1, column=0, padx=10, pady=10)
    
    entry_codigo = ttk.Entry()
    entry_codigo.bind("<Return>", lambda event: insert_treeviews(treeview_tabla_principal, entry_codigo.get()))
    #             treeview_tabla_principal, entry_codigo.get(),entry_cantidad.get(), 
    #             entry_codigo, entry_cantidad, label_total_1))
    entry_codigo.grid(row=1, column=1, padx=10, pady=10)
    


    label_cantidad = tk.Label(root, text="Cantidad :")
    label_cantidad.grid(row=2, column=0, padx=10, pady=10)
    
    entry_cantidad = tk.Entry()
    entry_cantidad.grid(row=2, column=1, padx=10, pady=10)
    # entry_cantidad.bind("<Return>", lambda event: llenar_tabla_principal(
    #              treeview_tabla_principal, entry_codigo.get(),entry_cantidad.get(), 
    #              entry_codigo, entry_cantidad, label_total_1))
    entry_cantidad.insert(0,1)
    # # El evento <FocusOut> se activa al cambiar de cursor a otro lado
    entry_cantidad.bind("<FocusOut>", validar_numero_int)


    boton_agregar = ttk.Button(root, text="Agregar", command= lambda:insert_treeviews(treeview_tabla_principal,entry_codigo.get())) 
    boton_agregar.grid(row= 2, column=2, padx=10, pady=10)

    boton_quitar = ttk.Button(root, text="Quitar", command= lambda:quitar_select(treeview_tabla_principal, label_total_1))
    boton_quitar.grid(row= 2, column=3, padx=10, pady=10)

    boton_confirmar = ttk.Button(root, text="Confirmar", command=lambda:confirmar(treeview_tabla_principal, entry_nombre_cliente, label_total_1, label_total, label_vuelto, entry_efectivo, radiobuton_var ))
    boton_confirmar.grid(row= 2, column=4, padx=10, pady=10)

    boton_cancelar = ttk.Button(root, text="Cancelar", command= lambda:button_cancelar(treeview_tabla_principal,label_total_1, label_total, label_vuelto, entry_efectivo))
    boton_cancelar.grid(row= 2, column=5, padx=10, pady=10)

    label_total_1 = tk.Label(root, text= "Total : ")
    label_total_1.grid(row=1, column=2, columnspan=2, padx=10, pady=10)
    label_total_1.config(font=("Arial", 14, "bold"), fg="black")

    treeview_tabla_principal = ttk.Treeview(root, columns=("id", "nombre", "cantidad",
                "precio", "total"), show="headings")
    treeview_tabla_principal.grid(row=3, column=0, rowspan=10 , columnspan=6, padx=10, pady=10)
    treeview_tabla_principal.heading("id", text="ID")
    treeview_tabla_principal.heading("nombre", text="Nombre")
    treeview_tabla_principal.heading("cantidad", text="Cantidad")
    treeview_tabla_principal.heading("precio", text="Precio")
    treeview_tabla_principal.heading("total", text="Total")
    treeview_tabla_principal.column("id", width=50)
    treeview_tabla_principal.column("cantidad", width=50)
    treeview_tabla_principal.column("precio", width=100)
    treeview_tabla_principal.column("total", width=100)

    

    #------------------------ RadioButonn ----------------------

    radiobuton_var = tk.IntVar()
    radiobuton_var.set(1)

    radiobuton_efectivo = ttk.Radiobutton(root, text="Efectivo", variable=radiobuton_var, value=1)
    radiobuton_efectivo.grid(row=13, column=0, padx=10, pady=10)

    
    radiobuton_efectivo_transferencia = ttk.Radiobutton(root, text="Efectivo-tranferencia", 
                variable=radiobuton_var, value=3)
    radiobuton_efectivo_transferencia.grid(row=13, column=1, padx=10, pady=10)

    
    radiobuton_transferencia = ttk.Radiobutton(root, text="Tranferencia", 
                variable=radiobuton_var, value=2)
    radiobuton_transferencia.grid(row=13, column=2, padx=10, pady=10)

        
    label_efectivo = ttk.Label(root, text="Monto :")
    label_efectivo.grid(row=14, column=0, padx=10, pady=10)

    entry_efectivo = ttk.Entry(root)
    entry_efectivo.bind("<Return>", lambda event:calcular_con_transferencia(radiobuton_var, 
                suma_total(treeview_tabla_principal), 
                entry_efectivo, label_total, label_vuelto))
    entry_efectivo.grid(row=14, column=1, padx=10, pady=10)
    entry_efectivo.insert(0,0)

    button_calcular = ttk.Button(root, text="Calcular", command= lambda: calcular_con_transferencia(radiobuton_var, 
                suma_total(treeview_tabla_principal), 
                entry_efectivo, label_total, label_vuelto))
    button_calcular.grid(row=14, column=2, padx=10, pady=10)

    label_vuelto = tk.Label(root, text= "Vuelto: 0")
    label_vuelto.grid(row=14, column=3, columnspan=2 , padx=10, pady=10)
    label_vuelto.config(font=("Arial", 14, "bold"), fg="red")

    label_total = tk.Label(root, text= f"Total :  ")
    label_total.grid(row=13, column=3, columnspan=2 , padx=10, pady=10)
    label_total.config(font=("Arial", 14, "bold"), fg="red")


    #------------------------Segunda tabla derecha --------------------------------

    frame1 = ttk.Labelframe(root, text="Tabla STOCK-PRECIO")
    frame1.grid(row=0, column=7, rowspan=15, columnspan=5, padx=10, pady=10)

    notebook =ttk.Notebook(frame1)
    notebook.pack(padx=10, pady=10, fill="both", expand=True)

    frame_notebook1 = ttk.Frame(notebook, padding=10)
    frame_notebook2 = ttk.Frame(notebook, padding=10)

    notebook.add(frame_notebook1, text="Precios-Stock")
    notebook.add(frame_notebook2, text="Consultas")

    #---------------- PRIMER PESTAÑA---------------------------------------------------

    boton_actualizar_tabla_stock_precio = ttk.Button(frame_notebook1, text="Actualizar", command= lambda:button_actualizar(treeview_tabla_stcok_precio))
    boton_actualizar_tabla_stock_precio.pack()

    treeview_tabla_stcok_precio = ttk.Treeview(frame_notebook1, columns=(" ", "id", "codigo", "marca", 
                                            "nombre", "stock", "precio"), show="headings")
    treeview_tabla_stcok_precio.pack(padx=10, pady=10)
    treeview_tabla_stcok_precio.heading(" ", text=" ", anchor="center")
    treeview_tabla_stcok_precio.heading("id", text="ID", anchor="center")
    treeview_tabla_stcok_precio.heading("codigo", text="Codigo", anchor="center")
    treeview_tabla_stcok_precio.heading("marca", text="Marca", anchor="center")
    treeview_tabla_stcok_precio.heading("nombre", text="Nombre", anchor="center")
    treeview_tabla_stcok_precio.heading("stock", text="Stock", anchor="center")
    treeview_tabla_stcok_precio.heading("precio", text="Precio", anchor="center")
    treeview_tabla_stcok_precio.column(" ", width=25)
    treeview_tabla_stcok_precio.column("id", width=50, anchor="center")
    treeview_tabla_stcok_precio.column("codigo", width=80, anchor="center")
    treeview_tabla_stcok_precio.column("marca", width=100)
    treeview_tabla_stcok_precio.column("nombre", width=170)
    treeview_tabla_stcok_precio.column("stock", width=50, anchor="center")
    treeview_tabla_stcok_precio.column("precio", width=100, anchor="center")

    llenar_tabla_stock(treeview_tabla_stcok_precio)

    frame_botones1 = ttk.Frame(frame_notebook1)
    frame_botones1.pack()

    boton_agregar_tabla_principal = ttk.Button(frame_botones1, text="Agregar a la lista", command= lambda:button_agregar_ala_lista(treeview_tabla_stcok_precio, treeview_tabla_principal))
    boton_agregar_tabla_principal.grid(row=0, column=0, padx=10, pady=10)
    
    boton_modificar_precio = ttk.Button(frame_botones1, text="Modificar Precio", command= lambda:button_modificar_precio(treeview_tabla_stcok_precio))
    boton_modificar_precio.grid(row=0, column=1, padx=10, pady=10)

  

    #------------------------------- segunda PESTAÑA ---------------------------------------

    frame_busqueda = ttk.Frame(frame_notebook2)
    frame_busqueda.pack(anchor="n")

    label_busqueda = ttk.Label(frame_busqueda, text="Codigo:")
    label_busqueda.pack(anchor="ne", side="left", padx=10, pady=10)

    entry_busqueda_codigo = ttk.Entry(frame_busqueda)
    entry_busqueda_codigo.pack(anchor="ne", side="left", padx=10, pady=10)

    boton_actualizar_consulta = ttk.Button(frame_busqueda, text="Actualizar")
    boton_actualizar_consulta.pack(padx=10, pady=10)  

    
    treeview_tabla_resultado_busqueda = ttk.Treeview(frame_notebook2, columns=("id", "codigo", 
                                            "nombre", "stock", "precio"), show="headings")
    treeview_tabla_resultado_busqueda.configure(height=3)
    treeview_tabla_resultado_busqueda.pack(padx=10, pady=10)
    treeview_tabla_resultado_busqueda.heading("id", text="ID", anchor="center")
    treeview_tabla_resultado_busqueda.heading("codigo", text="codigo", anchor="center")
    treeview_tabla_resultado_busqueda.heading("nombre", text="Nombre", anchor="center")
    treeview_tabla_resultado_busqueda.heading("stock", text="Stock", anchor="center")
    treeview_tabla_resultado_busqueda.heading("precio", text="Precio", anchor="center")
    treeview_tabla_resultado_busqueda.column("id", width=50, anchor="center")
    treeview_tabla_resultado_busqueda.column("nombre", anchor="center")
    treeview_tabla_resultado_busqueda.column("codigo", width=150, anchor="center")
    treeview_tabla_resultado_busqueda.column("stock", width=50, anchor="center")
    treeview_tabla_resultado_busqueda.column("precio", width=100, anchor="center")  



    root.mainloop()


if __name__ == "__main__":
    main()

