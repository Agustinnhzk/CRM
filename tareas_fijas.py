import tkinter as tk
from tkinter import messagebox
import sqlite3
import datetime

# Tareas por día
tareas_por_dia = {
    "Monday": ["Publicaciones Google", "Publicaciones Marketplace", "Seguimiento semana anterior", "Actualizar web", "Chatbot"],
    "Tuesday": ["Publicaciones Google", "Publicaciones Marketplace", "Alianzas comerciales", "Difusión WhatsApp", "Chatbot"],
    "Wednesday": ["Publicaciones Google", "Publicaciones Marketplace", "Capturas notebook", "Actualizar web", "Chatbot"],
    "Thursday": ["Publicaciones Google", "Publicaciones Marketplace", "Seguimientos", "Difusión WhatsApp", "Chatbot"],
    "Friday": ["Publicaciones Google", "Publicaciones Marketplace", "Capturas notebook", "Actualizar web", "Chatbot"]
}

# ------------------------------
# Hover botones
# ------------------------------
def hover_in(event):
    event.widget.config(bg="#E6BE00")  # Amarillo intenso

def hover_out(event):
    event.widget.config(bg="#FFD700")  # Dorado original

# ------------------------------
# Abrir ventana de tareas fijas
# ------------------------------
def abrir_tareas_fijas():
    ventana = tk.Toplevel()
    ventana.title("Tareas Fijas")
    ventana.geometry("600x600")
    ventana.configure(bg="#161616")

    # Conexión a la base
    conn = sqlite3.connect("crm.db")
    cursor = conn.cursor()

    # Crear tabla si no existe
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas_fijas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            tarea TEXT NOT NULL,
            completada INTEGER NOT NULL
        )
    """)

    # ------------------------------
    # Flecha para volver
    # ------------------------------
    def volver_dashboard():
        ventana.destroy()

    boton_volver = tk.Button(ventana, text="←", command=volver_dashboard, bg="#FFD700", fg="#000000", relief="flat")
    boton_volver.place(x=10, y=10, width=40, height=30)
    boton_volver.bind("<Enter>", hover_in)
    boton_volver.bind("<Leave>", hover_out)

    # ------------------------------
    # Fecha y título
    # ------------------------------
    hoy = datetime.date.today()
    dia_semana = hoy.strftime("%A")
    fecha_formato = hoy.strftime("%d de %B")

    tk.Label(ventana, text=f"{dia_semana} {fecha_formato}", font=("Segoe UI", 16), fg="white", bg="#161616").pack(pady=(20,5))
    tk.Label(ventana, text="Tareas Fijas", font=("Segoe UI", 14, "bold"), fg="white", bg="#161616").pack(pady=(0,20))

    # ------------------------------
    # Frame para tareas
    # ------------------------------
    frame_tareas = tk.Frame(ventana, bg="#161616")
    frame_tareas.pack(expand=True, fill="both", padx=20)

    # Cargar tareas del día
    cursor.execute("SELECT id, tarea, completada FROM tareas_fijas WHERE fecha = ?", (hoy.isoformat(),))
    filas = cursor.fetchall()

    if not filas:
        ejemplo_tareas = tareas_por_dia.get(dia_semana, [])
        for t in ejemplo_tareas:
            cursor.execute("INSERT INTO tareas_fijas (fecha, tarea, completada) VALUES (?, ?, ?)", (hoy.isoformat(), t, 0))
        conn.commit()
        cursor.execute("SELECT id, tarea, completada FROM tareas_fijas WHERE fecha = ?", (hoy.isoformat(),))
        filas = cursor.fetchall()

    # ------------------------------
    # Mostrar checkboxes
    # ------------------------------
    variables = []
    for fila in filas:
        id_tarea, tarea, completada = fila
        var = tk.IntVar(value=completada)
        chk = tk.Checkbutton(frame_tareas, text=f"🟡 {tarea}", variable=var, font=("Segoe UI", 12),
                             bg="#161616", fg="#FFFFFF", activebackground="#161616", activeforeground="#FFFFFF",  selectcolor="#000000")
        chk.pack(anchor="w", pady=5, fill="x")
        variables.append((id_tarea, var))

    # ------------------------------
    # Guardar cambios
    # ------------------------------
    def guardar():
        for id_tarea, var in variables:
            cursor.execute("UPDATE tareas_fijas SET completada = ? WHERE id = ?", (var.get(), id_tarea))
        conn.commit()
        messagebox.showinfo("Guardado", "Tareas guardadas correctamente")
        ventana.destroy()

    boton_guardar = tk.Button(ventana, text="Guardar", command=guardar, bg="#FFD700", fg="#161616", font=("Segoe UI", 12, "bold"), relief="flat")
    boton_guardar.pack(side="right", padx=20, pady=20)
    boton_guardar.bind("<Enter>", hover_in)
    boton_guardar.bind("<Leave>", hover_out)

    # ------------------------------
    # Historial semanal
    # ------------------------------
    def abrir_historial():
        ventana_hist = tk.Toplevel()
        ventana_hist.title("Historial de Tareas")
        ventana_hist.geometry("500x500")
        ventana_hist.configure(bg="#161616")

        frame = tk.Frame(ventana_hist, bg="#161616")
        frame.pack(expand=True, fill="both")
        canvas = tk.Canvas(frame, bg="#161616", highlightthickness=0)
        scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#161616")

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        cursor.execute("SELECT DISTINCT strftime('%Y-%W', fecha) FROM tareas_fijas ORDER BY fecha DESC")
        semanas = [fila[0] for fila in cursor.fetchall()]
        indice_semana = 0

        def mostrar_semana(indice):
            for widget in scrollable_frame.winfo_children():
                widget.destroy()
            semana_actual = semanas[indice]
            cursor.execute("""
                SELECT fecha, tarea, completada
                FROM tareas_fijas
                WHERE strftime('%Y-%W', fecha) = ?
                ORDER BY fecha ASC
            """, (semana_actual,))
            filas_sem = cursor.fetchall()
            dia_actual = None
            for fecha_str, tarea, completada in filas_sem:
                fecha = datetime.datetime.strptime(fecha_str, "%Y-%m-%d").date()
                if dia_actual != fecha:
                    dia_actual = fecha
                    tk.Label(scrollable_frame, text=f"{dia_actual.strftime('%A %d de %B')}", font=("Segoe UI", 12, "bold"), fg="#FFFFFF", bg="#161616").pack(anchor="w", pady=(10,2))
                estado = "✅" if completada else "❌"
                tk.Label(scrollable_frame, text=f"{tarea} {estado}", anchor="w", fg="#FFFFFF", bg="#161616").pack(fill="x", padx=20)

        def cambiar_semana(direccion):
            nonlocal indice_semana
            indice_semana += direccion
            if indice_semana < 0:
                indice_semana = 0
            elif indice_semana >= len(semanas):
                indice_semana = len(semanas)-1
            mostrar_semana(indice_semana)

        btn_ant = tk.Button(ventana_hist, text="Semana anterior", command=lambda: cambiar_semana(1), bg="#FFD700", fg="#161616", relief="flat")
        btn_sig = tk.Button(ventana_hist, text="Siguiente semana", command=lambda: cambiar_semana(-1), bg="#FFD700", fg="#161616", relief="flat")
        btn_ant.pack(side="left", padx=10, pady=5)
        btn_sig.pack(side="right", padx=10, pady=5)
        btn_ant.bind("<Enter>", hover_in)
        btn_ant.bind("<Leave>", hover_out)
        btn_sig.bind("<Enter>", hover_in)
        btn_sig.bind("<Leave>", hover_out)

        if semanas:
            mostrar_semana(indice_semana)
        else:
            tk.Label(scrollable_frame, text="No hay tareas registradas", fg="#161616", bg="#FFFFFF").pack()

    boton_historial = tk.Button(ventana, text="Historial", command=abrir_historial, bg="#FFD700", fg="#161616", font=("Segoe UI", 12, "bold"), relief="flat")
    boton_historial.pack(side="left", padx=20, pady=20)
    boton_historial.bind("<Enter>", hover_in)
    boton_historial.bind("<Leave>", hover_out)
