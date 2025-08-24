import tkinter as tk
from tkinter import messagebox
import mysql.connector
from tkcalendar import DateEntry

#---------CONEXION DE MYSQL------------

def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="lista_tareas"
    )



#-------Pestaña de registro------------

def ventana_registrarse():

    #cierre de la pestaña principal

    

    #------Registrar datos del usuario--------

    def guardar_usuario():
        usuario = entry_usuario.get()
        contraseña = entry_contraseña.get()
        
        if not usuario or not contraseña:
            messagebox.showwarning("Campos vacios", "Porfavor completa todos los datos")
            return

        try:
            #conectando base de datos
            conn = conectar()
            cursor = conn.cursor()
            sql = "INSERT INTO personas(nombre, contraseña) VALUES (%s, %s)"
            valores = (usuario, contraseña)
            cursor.execute(sql, valores)
            conn.commit()
            conn.close()

            #cierre de las entradas
            messagebox.showinfo("Exito", "datos guardados correctamente")
            entry_usuario.delete(0,tk.END)
            entry_contraseña.delete(0,tk.END)
            reg_win.destroy()
            
            ventana_logearse()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar en la base de datos\n{e}")


    reg_win = tk.Toplevel(ventana)
    reg_win.title("Registro")
    reg_win.geometry("500x450")

    #campo de registro
    tk.Label(reg_win, text="Usuario: ").pack(pady=5)
    entry_usuario = tk.Entry(reg_win)
    entry_usuario.pack(pady=5)

    tk.Label(reg_win, text= "Contraseña: ").pack(pady=5)
    entry_contraseña = tk.Entry(reg_win, show="*")
    entry_contraseña.pack(pady=5)

    tk.Button(reg_win, text="registrar", command=guardar_usuario, bg="green", fg="white").pack(pady=20)
    
    


def ventana_logearse():

    
    #--------funcion para validar datos--------
    def validar_datos():
        usuario = entry_usuario.get()
        contraseña = entry_contraseña.get()

        if not usuario or not contraseña:
            messagebox.showwarning("Campos vacios", "Porfavor completar todos los datos")
        
        try:
            #conectando base de datos
            conn = conectar()
            cursor = conn.cursor()
            sql = "SELECT * FROM personas WHERE nombre = %s AND contraseña = %s"
            valores = (usuario, contraseña)
            cursor. execute(sql, valores)
            resultado = cursor.fetchone() #guardar resultado
            conn.close()

            if resultado:
                messagebox.showinfo("Exito", f"Bienvenido {usuario}")
                log_win.destroy()
                ventana_tareas(usuario)
            else:
                messagebox.showerror("Error", "Usuario o contraseña incorrectos")
                log_win.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un problema: {e}")

    log_win = tk.Toplevel(ventana)
    log_win.title("Login")
    log_win.geometry("500x450")

    #campos de login
    tk.Label(log_win, text="Usuario: ").pack(pady=5)
    entry_usuario = tk.Entry(log_win)
    entry_usuario.pack(pady=5)

    tk.Label(log_win, text="Contraseña").pack(pady=5)
    entry_contraseña = tk.Entry(log_win, show="*")
    entry_contraseña.pack(pady=5)

    tk.Button(log_win, text="Ingresar", command=validar_datos, bg="blue", fg="white").pack(pady=20)


    

#-------- ventana de tareas ------
def ventana_tareas(usuario):

     # Obtener el ID del usuario al iniciar la ventana
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM personas WHERE nombre = %s", (usuario,))
        resultado = cursor.fetchone()
        conn.close()

        if resultado:
            usuario_id = resultado[0]
        else:
            messagebox.showerror("Error", "Usuario no encontrado en la base de datos")
            return
    except Exception as e:
        messagebox.showerror("Error", "No se pudo conectar para obtener el ID del usuario")
        return

    #-----agregar tareas----
    def agregar_tareas():
        tarea = entry_tareas.get()
        descripcion = entry_descripcion.get()
        inicio = fecha_inicio.get_date()
        final = fecha_fin.get_date()


        if not tarea or not descripcion or not inicio or not final:
            messagebox.showwarning("Campos vacios", "Porfavor completar todos los campos")
            return
        
        try:
            conn = conectar()
            cursor = conn.cursor()
            sql = "INSERT INTO tareas (nombre_tarea, descripcion_tarea, fecha_inicio, fecha_final, id) VALUES (%s, %s, %s, %s, %s)" 
            valores = (tarea, descripcion, inicio, final, usuario_id)
            cursor.execute(sql, valores)
            conn.commit()
            conn.close()

            #cierre de las entradas
            messagebox.showinfo("Exito", "Tarea guardada con exito")
            entry_tareas.delete(0,tk.END)
            entry_descripcion.delete(0,tk.END)
            fecha_inicio.delete(0,tk.END)

            consultar_datos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar en la base de datos")
    
    def consultar_datos():
      
        try:
            conn = conectar()
            cursor = conn.cursor()
            sql = "SELECT id_tarea,  nombre_tarea, descripcion_tarea, fecha_inicio, fecha_final FROM tareas WHERE id = %s"
            cursor.execute(sql, (usuario_id,))
            resultados = cursor.fetchall()
            conn.close()

            lista_tareas.delete(0, tk.END)  # Limpiar antes de mostrar

            if resultados:
                messagebox.showinfo("Éxito", "Tareas encontradas en el registro")
                for fila in resultados:
                    id_tarea, nombre_tarea, descripcion_tarea, fecha_inicio_tarea, fecha_final_tarea = fila
                    lista_tareas.insert(
                        tk.END,
                        f"Id: {id_tarea}, Tarea: {nombre_tarea}.   Descripción: {descripcion_tarea}, Inicio: {fecha_inicio_tarea}, Final: {fecha_final_tarea}"
                    )
            else:
                messagebox.showinfo("Sin tareas", "No se encontraron tareas registradas para este usuario")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo consultar en la base de datos")
    
    def eliminar_tarea():
        # Obtener el índice de la tarea seleccionada
        seleccion_idx = lista_tareas.curselection()

        if not seleccion_idx:
            messagebox.showwarning("Advertencia", "Selecciona una tarea para eliminar.")
            return
        
        # Obtener el nombre completo de la tarea usando el índice
        seleccion = lista_tareas.get(seleccion_idx)
        
        try:
            id_tarea = seleccion.split(",")[0].replace("Id:", "").strip()
        
        except IndexError:
            messagebox.showerror("Error", "No se pudo extraer el id de la tarea correctamente.")
            return
        
        confirmacion = messagebox.askyesno("Confirmar", f"¿Eliminar la tarea con ID '{id_tarea}'?")
        if not confirmacion:
            return
        
        try:
            # Conexión a la base de datos
            conn = conectar()
            cursor = conn.cursor()
            
            # Usamos el id_tarea para eliminar la tarea
            query = "DELETE FROM tareas WHERE id_tarea = %s"
            
            # Ejecutar la consulta para eliminar la tarea
            cursor.execute(query, (id_tarea,))
            conn.commit()
            
            # Cerrar la conexión
            cursor.close()
            conn.close()
            
            messagebox.showinfo("Éxito", f"Tarea con ID '{id_tarea}' eliminada correctamente.")
            
            # Limpiar la lista y recargar las tareas después de eliminar
            lista_tareas.delete(0, tk.END)  # Limpiar el Listbox antes de recargar
            consultar_datos()  # Llamar a la función que recarga las tareas

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar la tarea:\n{e}")
    

        
            

    tareas_win = tk.Toplevel(ventana)
    tareas_win.title("Mis tareas")
    tareas_win.geometry("850x870")

    tk.Label(tareas_win, text=f"Bienvenido, {usuario}").pack(pady=10)

    tk.Label(tareas_win, text="Escribir tarea:").pack(pady=5)
    entry_tareas =tk.Entry(tareas_win, width=40)
    entry_tareas.pack(pady=5)

    tk.Label(tareas_win, text="Descripcion o detalles sobre tarea: ").pack(pady=5)
    entry_descripcion =tk.Entry(tareas_win, width=40)
    entry_descripcion.pack(pady=5)

    tk.Label(tareas_win, text="Fecha de inicio").pack(pady=5)
    fecha_inicio =DateEntry(tareas_win, date_pattern="yyyy-mm-dd")
    fecha_inicio.pack(pady=5)

    tk.Label(tareas_win, text="Fecha final").pack(pady=5)
    fecha_fin =DateEntry(tareas_win, date_pattern="yyyy-mm-dd")
    fecha_fin.pack(pady=5)

    btn_guardar = tk.Button(tareas_win, text="Agregar tareas",command=agregar_tareas, bg="blue", fg="white")
    btn_guardar.pack(pady=15)


    btn_consultar = tk.Button(tareas_win, text="Consultar",command=consultar_datos, bg="purple", fg="white")
    btn_consultar.pack(pady=15)


    tk.Label(tareas_win, text="tareas registradas").pack(pady=5)
    lista_tareas = tk.Listbox(tareas_win, width=80, height=10)
    lista_tareas.pack(pady=15)

    btn_eliminar = tk.Button(tareas_win, text="eliminar",command=eliminar_tarea, bg="red", fg="white")
    btn_eliminar.pack(pady=15)

    
    
    
    
ventana = tk.Tk()
ventana.title("Sesion de registro")
ventana.geometry("300x150")

tk.Label(ventana, text="Eres nuevo?").pack(pady=5)

btn_si =  tk.Button(ventana,text="Si", command= ventana_registrarse, bg="green", fg="white")
btn_si.pack(pady=15)

btn_no =  tk.Button(ventana,text="No", command= ventana_logearse, bg="blue", fg="white")
btn_no.pack(pady=5)


ventana.mainloop()