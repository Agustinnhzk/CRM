import tkinter as tk
from tkinter import messagebox, simpledialog
import sqlite3
import datetime
from agenda import obtener_eventos  # Importamos para traer tareas desde agenda

DB_FILE = "crm.db"

# ------------------------------
# Inicializar DB
# ------------------------------
def inicializar_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas_diarias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tarea TEXT NOT NULL,
            fecha TEXT NOT NULL,
            hecha INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

# ------------------------------
# Guardar tarea
# ------------------------------
def guardar_tarea(tarea, fecha):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tareas_diarias (tarea, fecha) VALUES (?, ?)", (tarea, fecha))
    conn.commit()
    conn.close()

# ------------------------------
# Obtener tareas de un día
# ------------------------------
def obtener_tareas(fecha):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, tarea, hecha FROM tareas_diarias WHERE fecha = ?", (fecha,))
    tareas = cursor.fetchall()
    conn.close()
    return tareas

# ------------------------------
# Actualizar estado de tarea
# ------------------------------
def actualizar_tarea(id_tarea, hecha):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE tareas_diarias SET hecha = ? WHERE id = ?", (hecha, id_tarea))
    conn.commit()
    conn.close()

# ------------------------------
# Ventana principal de tareas diarias
# ------------------------------
def abrir_tareas_diarias():
    inicializar_db()

    ventana = tk.Toplevel()
    ventana.title("Tareas Diarias")
    ventana.geometry("600x600")
    ventana.configure(bg="#161616")

    hoy = datetime.date.today()
    dia_semana = hoy.strftime("%A")
    fecha_formato = hoy.strftime("%d de %B")
    texto_fecha = f"{dia_semana} {fecha_formato}"

    tk.Label(ventana, text=texto_fecha, font=("Segoe UI", 16), fg="#FFFFFF", bg="#161616").pack(pady=(20,5))
    tk.Label(ventana, text="Tareas Diarias", font=("Segoe UI", 14, "bold"), fg="#FFFFFF", bg="#161616").pack(pady=(0,20))

    frame_contenedor = tk.Frame(ventana, bg="#161616")
    frame_contenedor.pack(expand=True, fill="both", padx=20, pady=10)

    canvas = tk.Canvas(frame_contenedor, bg="#161616", highlightthickness=0)
    scrollbar = tk.Scrollbar(frame_contenedor, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#161616")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    variables = []

    # ------------------------------
    # Mostrar tareas de hoy (DB)
    # ------------------------------
    tareas_hoy = obtener_tareas(str(hoy))
    for t in tareas_hoy:
        tid, tarea_texto, hecha = t
        var = tk.IntVar(value=hecha)
        chk = tk.Checkbutton(
            scrollable_frame,
            text=f"🟡 {tarea_texto}",
            variable=var,
            font=("Segoe UI", 12),
            fg="#FFFFFF",
            bg="#161616",
            selectcolor="#161616",
            activebackground="#161616",
            activeforeground="#161616"
        )
        chk.pack(anchor="w", pady=2)
        variables.append((tid, var))

    # ------------------------------
    # Importar tareas desde agenda
    # ------------------------------
    eventos_hoy = obtener_eventos(str(hoy))
    for eid, evento in eventos_hoy:
        if not any(evento == t[1] for t in tareas_hoy):
            guardar_tarea(evento, str(hoy))
            var = tk.IntVar(value=0)
            chk = tk.Checkbutton(
                scrollable_frame,
                text=f"🟡 {evento}",
                variable=var,
                font=("Segoe UI", 12),
                fg="#FFFFFF",
                bg="#161616",
                selectcolor="#161616",
                activebackground="#161616",
                activeforeground="#161616"
            )
            chk.pack(anchor="w", pady=2)
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM tareas_diarias WHERE tarea=? AND fecha=?", (evento, str(hoy)))
            tid = cursor.fetchone()[0]
            conn.close()
            variables.append((tid, var))

    # ------------------------------
    # Guardar estado
    # ------------------------------
    def guardar():
        for tid, var in variables:
            actualizar_tarea(tid, var.get())
        messagebox.showinfo("Guardado", "Estado de tareas actualizado")

    tk.Button(
        ventana, text="Guardar", command=guardar,
        bg="gold", #161616", font=("Segoe UI", 12, "bold")
    ).pack(side="right", padx=20, pady=20)

    # ------------------------------
    # Agregar tarea nueva
    # ------------------------------
    def agregar_tarea():
        tarea_nueva = simpledialog.askstring("Nueva tarea", "Ingrese la tarea:")
        if tarea_nueva:
            guardar_tarea(tarea_nueva, str(hoy))
            var = tk.IntVar(value=0)
            chk = tk.Checkbutton(
                scrollable_frame,
                text=f"🟡 {tarea_nueva}",
                variable=var,
                font=("Segoe UI", 12),
                fg="#FFFFFF",
                bg="#161616",
                selectcolor="#161616",
                activebackground="#161616",
                activeforeground="gold"
            )
            chk.pack(anchor="w", pady=2)
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM tareas_diarias WHERE tarea=? AND fecha=?", (tarea_nueva, str(hoy)))
            tid = cursor.fetchone()[0]
            conn.close()
            variables.append((tid, var))

    tk.Button(
        ventana, text="+", font=("Segoe UI", 14, "bold"), command=agregar_tarea,
        bg="gold", fg="#161616"
    ).place(x=550, y=10, width=40, height=40)

    # ------------------------------
    # Botón para abrir historial semanal
    # ------------------------------
    tk.Button(
        ventana, text="Historial", command=abrir_historial,
        bg="gold", fg="#161616", font=("Segoe UI", 10, "bold")
    ).place(x=480, y=10, width=60, height=40)


# ------------------------------
# Historial semanal
# ------------------------------
def abrir_historial():
    historial = tk.Toplevel()
    historial.title("Historial Semanal")
    historial.geometry("600x600")
    historial.configure(bg="#161616")

    lunes_actual = datetime.date.today() - datetime.timedelta(days=datetime.date.today().weekday())
    semana_offset = [0]

    frame_contenedor = tk.Frame(historial, bg="#161616")
    frame_contenedor.pack(expand=True, fill="both", padx=20, pady=10)

    canvas = tk.Canvas(frame_contenedor, bg="#161616", highlightthickness=0)
    scrollbar = tk.Scrollbar(frame_contenedor, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#161616")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    variables = []

    def refrescar(fecha_inicio):
        for widget in scrollable_frame.winfo_children():
            widget.destroy()
        variables.clear()

        for i in range(5):
            dia = fecha_inicio + datetime.timedelta(days=i)
            dia_str = dia.strftime("%A %d de %B")
            tk.Label(
                scrollable_frame, text=dia_str, font=("Segoe UI", 12, "bold"),
                fg="#FFFFFF", bg="#161616"
            ).pack(anchor="w", pady=(10,2))

            tareas = obtener_tareas(str(dia))
            if tareas:
                for t in tareas:
                    tid, tarea_texto, hecha = t
                    var = tk.IntVar(value=hecha)
                    chk = tk.Checkbutton(
                        scrollable_frame,
                        text=f"🟡 {tarea_texto}",
                        variable=var,
                        font=("Segoe UI", 12),
                        fg="#FFFFFF",
                        bg="#161616",
                        selectcolor="#161616",
                        activebackground="#161616",
                        activeforeground="gold"
                    )
                    chk.pack(anchor="w", padx=20, pady=2)
                    variables.append((tid, var))
            else:
                tk.Label(
                    scrollable_frame, text="No hay tareas", font=("Segoe UI", 10, "italic"),
                    fg="#FFFFFF", bg="#161616"
                ).pack(anchor="w", padx=20)

    def cambiar_semana(dias):
        semana_offset[0] += dias
        nueva_lunes = lunes_actual + datetime.timedelta(days=semana_offset[0]*7)
        refrescar(nueva_lunes)

    tk.Button(
        historial, text="< Semana anterior", command=lambda: cambiar_semana(-1),
        bg="gold", fg="#161616", font=("Segoe UI", 10, "bold")
    ).place(x=20, y=560)

    tk.Button(
        historial, text="Semana siguiente >", command=lambda: cambiar_semana(1),
        bg="gold", fg="#161616", font=("Segoe UI", 10, "bold")
    ).place(x=450, y=560)

    refrescar(lunes_actual)

